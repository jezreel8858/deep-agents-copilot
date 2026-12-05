'use strict';

// Servidor MCP local (stdio) da governança adaptativa no Agent Mode da IDE.
// - assess_execution_profile: executa a política Python compartilhada e registra o
//   perfil por trace (memória do processo; após o lock, reavaliações só sobem o perfil).
// - validate_advisory_receipt: valida o recibo consultivo contra o despacho e contra
//   o perfil registrado para o mesmo trace.
// - Cada avaliação é anexada a uma trilha local de auditoria (.context/audit, gitignored;
//   DAC_AUDIT_DIR sobrepõe). Falha de escrita nunca altera o perfil.
// - Com workflow que tem molde, devolve o pipeline compilado pela politica estrutural e pelo perfil (router copia sem editar).
// - Sem trace na 1ª avaliação, o servidor gera um trace único (carimbo real + aleatório).
// Sem rede e sem comandos montados com texto do chat.

const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');
const { spawnSync } = require('node:child_process');
const { createHash, randomBytes, randomUUID } = require('node:crypto');
const {
  validateDispatchReceipt, extractReceiptFromText, matchesCapabilityReceipt,
  receiptDispatchModeReason, receiptPlanConformanceReason, structuredBlockReasonErrors, normalizeProjectPath,
} = require('./validate_step_receipt');

const VALIDATE = 'validate_advisory_receipt';
const ASSESS = 'assess_execution_profile';
const STEP = 'validate_step_receipt';
const RESOLVE = 'resolve_target_project';
const DELIVERY_ROLES = ['arch-advisor', 'developer', 'test-engineer'];
const PROJECTS_FILE = process.env.DAC_PROJECTS_FILE
  || path.resolve(__dirname, '..', '..', '.github', 'projects.local.yaml');
const RECEIPT_FIELDS = ['receipt_id', 'n', 'agent', 'banner_ref', 'handoff_seq', 'artefato',
  'plan_ref', 'gate_resolucao', 'verdict_from_agent', 'status'];
const MAX_TEXT = 32768;
const MAX_TRACES = 256;
const CLASSIFIER_TIMEOUT_MS = 15000;
const GRAPH_RECEIPT_TIMEOUT_MS = 180000;
const GRAPH_COMPILE_TIMEOUT_MS = 30000;
const GRAPH_PREFLIGHT_TIMEOUT_MS = 45000;
const VERSIONS = new Set(['2024-11-05', '2025-03-26', '2025-06-18', '2025-11-25']);
const CLASSIFIER = path.resolve(
  __dirname, '..', 'headless-governance-runner', 'src', 'governance_runner', 'execution_profile.py',
);
const CONTEXT_RESOLVER = path.join(path.dirname(CLASSIFIER), 'routing', 'stack_context.py');
const PIPELINE_TEMPLATES = path.resolve(
  __dirname, '..', '..', '.github', 'agents', 'workflows', 'pipeline-templates.json',
);
const GOVERNANCE_ROOT = path.resolve(__dirname, '..', '..');
const GRAPH_POLICY = path.resolve(path.dirname(CLASSIFIER), 'routing', 'graph_policy.py');
let requestMemo;
function runtimeFingerprint() {
  if (requestMemo) return requestMemo.fingerprint ??= readRuntimeFingerprint();
  return readRuntimeFingerprint();
}

function readRuntimeFingerprint() {
  try {
    const hash = createHash('sha256');
    for (const file of [__filename, CLASSIFIER, PIPELINE_TEMPLATES, GRAPH_POLICY,
      CONTEXT_RESOLVER,
      path.resolve(GOVERNANCE_ROOT, '.github', 'agents', 'catalog.yaml'),
      path.resolve(GOVERNANCE_ROOT, 'tools', 'bootstrap', 'graph_evidence.py')]) {
      hash.update(fs.readFileSync(file));
    }
    return hash.digest('hex');
  } catch {
    return 'unavailable';
  }
}
const RUNTIME_FINGERPRINT = runtimeFingerprint();
const AUDIT_DIR = process.env.DAC_AUDIT_DIR
  || path.resolve(__dirname, '..', '..', '.context', 'audit');
const PROFILES = ['FAST', 'STANDARD', 'STRICT'];
const RISKS = ['LOW', 'MODERATE', 'HIGH', 'CRITICAL', 'UNKNOWN'];
const STATUSES = ['CONFIRMED', 'PROVISIONAL'];
const IMPACTS = [
  'SECURITY', 'SENSITIVE_DATA', 'DATA_INTEGRITY', 'SCHEMA_MIGRATION', 'PUBLIC_CONTRACT_BREAK',
  'TRANSACTIONS_OR_CONCURRENCY', 'CRITICAL_BUSINESS_RULE', 'PRODUCTION_OPERATIONS',
  'GOVERNANCE_CONTROLS', 'MAJOR_MIGRATION', 'HIGH_BLAST_RADIUS', 'DESTRUCTIVE_OPERATION',
  'CRITICAL_INCIDENT',
];
const EVIDENCE_FLAGS = [
  'mutates', 'scope_verified', 'high_confidence', 'light_eligible',
  'docs_exemption_verified', 'conflicting', 'scope_drift',
];

const token = { type: 'string', pattern: '^[a-zA-Z0-9._-]{1,128}$' };
const revisionDigest = { type: 'string', pattern: '^[0-9a-f]{64}$' };
const agent = { type: 'string', pattern: '^@[a-z0-9-]{1,100}$' };
const integer = { type: 'integer', minimum: 1, maximum: Number.MAX_SAFE_INTEGER };
const flag = { type: 'boolean' };
const described = (description) => ({ ...flag, description });
const CORE_FIELDS = ['mutates', 'scope_verified', 'high_confidence', 'impacts'];
const FLAG_DESCRIPTIONS = {
  mutates: 'Obrigatório. false para workflow consultivo/Q&A; true se o workflow altera arquivos.',
  scope_verified: 'Obrigatório. Na triagem: true se o pedido nomeia alvo concreto (arquivo, símbolo ou tela) '
    + 'em um único módulo; false caso contrário. Não exige ler o arquivo.',
  high_confidence: 'Obrigatório. true só se o banner declara Confiança: alta; média ou baixa → false.',
  light_eligible: 'Só após verificação por etapa (tier light R-064).',
  docs_exemption_verified: 'Só após verificação por etapa (isenção docs R-064).',
  conflicting: 'true se os fatos do pedido se contradizem.',
  scope_drift: 'true se o escopo cresceu além do despachado.',
};

const validateProperties = {
  trace: token, n: integer, agent, handoff_seq: integer,
  text: { type: 'string', maxLength: MAX_TEXT },
};
const structuralList = (pattern) => ({
  type: 'array', maxItems: 64, uniqueItems: true,
  items: { type: 'string', pattern },
});
const structuralProperties = {
  kind: { type: 'string', enum: ['local', 'structural', 'cross_repo', 'runtime', 'documentary', 'cosmetic', 'conceptual', 'unknown'] },
  project: { type: 'string', maxLength: 100, pattern: '^[a-z0-9]+(?:-[a-z0-9]+)*$' },
  plan_ref: { type: 'string', maxLength: 240, pattern: '^docs/plans/(?:implementation|governance)/[A-Za-z0-9._-]+[.]md$' },
  baseline: { type: ['string', 'null'], pattern: '^[a-f0-9]{40}(?:[a-f0-9]{24})?$' },
  source: { type: 'string', enum: ['declared', 'binding', 'step_observed', 'step_verified', 'unknown'] },
  non_code_basis: { type: 'string', enum: ['environment_only', 'documentation_only', 'visual_only', 'conceptual_only'] },
  facts_only: { type: 'boolean', description: 'Technical Analysis restrita a fatos estruturais.' },
  affected_projects: {
    type: 'object', maxProperties: 8, additionalProperties: {
      type: 'object', additionalProperties: false, required: ['baseline', 'allowed_files'],
      properties: {
        baseline: { type: 'string', pattern: '^[a-f0-9]{40}(?:[a-f0-9]{24})?$' },
        allowed_files: structuralList('^[A-Za-z0-9_./?* -]{1,220}$'),
      },
    },
  },
  migration_batches: {
    type: 'array', maxItems: 8, items: {
      type: 'object', additionalProperties: false, required: ['id', 'target_files'],
      properties: { id: { type: 'string', pattern: '^[a-z0-9]+(?:-[a-z0-9]+)*$', maxLength: 48 },
        target_files: structuralList('^[A-Za-z0-9_./ -]{1,220}$') },
    },
  },
  symbols: structuralList('^[A-Za-z0-9_$.:/@#<>-]{1,200}$'),
  target_files: structuralList('^[A-Za-z0-9_./ -]{1,220}$'),
  target_modules: structuralList('^[A-Za-z0-9_$.:/@#<>-]{1,200}$'),
  endpoints: structuralList('^[A-Za-z0-9_./:{}?* -]{1,220}$'),
  target_hints: structuralList('^[A-Za-z0-9_./:@# -]{1,160}$'),
  allowed_files: structuralList('^[A-Za-z0-9_./?* -]{1,220}$'),
};
const capabilityProperties = { agent: { ...token, pattern: '^@?[a-zA-Z0-9._-]{1,128}$' }, mode: { type: 'string', pattern: '^[a-z][a-z0-9_:-]{0,79}$' },
  step_id: token, legacy_submode: { type: 'string', enum: ['extract', 'validate'] } };
const stateRevisionSpec = { type: 'integer', minimum: 1 };
const assessProperties = {
  expected_state_revision: stateRevisionSpec,
  prepare_first: { type: 'boolean' },
  lifecycle_version: { type: 'integer', minimum: 1, description: 'Opt-in ao criar um trace de workflow (versão 1).' },
  trace: token,
  project_binding: revisionDigest,
  requested_capability: {
    type: 'object', additionalProperties: false, required: ['agent', 'mode'], properties: capabilityProperties,
  },
  evidence: {
    type: 'object',
    additionalProperties: false,
    properties: {
      ...Object.fromEntries(EVIDENCE_FLAGS.map((key) => [key, described(FLAG_DESCRIPTIONS[key])])),
      impacts: {
        type: 'array', uniqueItems: true, items: { type: 'string', enum: IMPACTS },
        description: 'Obrigatório. Gatilhos acionados pelo pedido; [] quando avaliado sem gatilho.',
      },
    },
  },
  locked: flag,
  structural: {
    type: 'object', additionalProperties: false, properties: structuralProperties,
    description: 'Escopo estrutural parcial. A omissao usa a politica do workflow. '
      + 'Informe alvos declarados ou vinculados. Observacoes de etapa sao preliminares ate a validacao Graph-First.',
  },
  workflow: {
    type: 'string', pattern: '^WORKFLOW-[A-Z-]{1,60}$',
    description: 'Workflow escolhido; com molde, o retorno traz pipeline para copiar sem editar.',
  },
};

const resolveProperties = {
  id: { type: 'string', pattern: '^[a-z0-9][a-z0-9._-]{0,99}$' },
  module: { type: 'string', maxLength: 512, description: 'Caminho POSIX do módulo relativo ao projeto registrado.' },
  role: { type: 'string', enum: DELIVERY_ROLES },
  phase: { type: 'string', pattern: '^[a-z_]{1,32}$' },
  mode: capabilityProperties.mode,
  trace: token, step_id: token, step_attempt_id: token,
  load_required: { type: 'boolean', description: 'Leitura explícita do conteúdo obrigatório somente para a fase atual.' },
  contextual_skills: { type: 'array', maxItems: 8, uniqueItems: true, items: { type: 'string', pattern: '^[a-z0-9-]{1,100}$' } },
};

const evidencePageProperties = {
  step_id: token, evidence_id: { type: 'string', pattern: '^[a-f0-9]{64}$' },
  offset: { type: 'integer', minimum: 0, maximum: 262144 },
};

const TOOLS = [
  {
    name: ASSESS,
    description: 'Classifica o perfil de execução (FAST/STANDARD/STRICT) pela política compartilhada '
      + 'e registra o resultado para o trace. Com locked=true (plano aprovado ou mutação iniciada), '
      + 'reavaliações do mesmo trace não reduzem o perfil. Na 1ª avaliação omita trace: o servidor '
      + 'gera e devolve trace (use-o como workflow_trace_id). Não aprova plano, escopo ou escrita.',
    annotations: { readOnlyHint: true, openWorldHint: false },
    inputSchema: {
      type: 'object', additionalProperties: false, required: ['evidence'],
      properties: assessProperties,
    },
  },
  {
    name: VALIDATE,
    description: 'Valida o recibo consultivo original contra o despacho e o perfil registrado para o '
      + 'trace. Não verifica alterações em disco nem autoriza efeitos.',
    annotations: { readOnlyHint: true, openWorldHint: false },
    inputSchema: {
      type: 'object', additionalProperties: false, required: Object.keys(validateProperties),
      properties: validateProperties,
    },
  },
  {
    name: STEP,
    description: 'Valida o recibo da etapa, devolve o veredito e o próximo despacho. '
      + 'Com evidence_page, lê apenas uma página de prova. Com dispatch_query, consulta a etapa pendente sem autorizar execução.',
    annotations: { readOnlyHint: true, openWorldHint: false },
    inputSchema: {
      type: 'object', additionalProperties: false, required: ['trace'],
      properties: {
        ...validateProperties,
        dispatch_query: { const: true },
        requested_agent: validateProperties.agent,
        prepare_step: { const: true },
        expected_state_revision: stateRevisionSpec,
        step_attempt_id: token,
        reconcile_step: { enum: ['suspend', 'confirmed_not_run'] },
        confirmation_ref: token,
        expected_pipeline_revision: revisionDigest,
        evidence_page: {
          type: 'object', additionalProperties: false, required: Object.keys(evidencePageProperties),
          properties: evidencePageProperties,
        },
      },
      oneOf: [
        { required: ['n', 'agent', 'handoff_seq', 'text'], maxProperties: 5 },
        { required: ['evidence_page'], maxProperties: 2 },
        { required: ['prepare_step', 'expected_state_revision'], maxProperties: 4 },
        { required: ['reconcile_step', 'step_attempt_id', 'expected_state_revision'], maxProperties: 5 },
        { required: ['n', 'agent', 'handoff_seq', 'text', 'expected_state_revision', 'step_attempt_id'], maxProperties: 7 },
        { required: ['dispatch_query'], maxProperties: 4,
          propertyNames: { enum: ['trace', 'dispatch_query', 'expected_pipeline_revision', 'requested_agent'] } },
      ],
    },
  },
  {
    name: RESOLVE,
    description: 'Lê o registro local de projetos (.github/projects.local.yaml). Sem id, lista os projetos '
      + 'para as opções da pergunta de alvo. Com id, devolve projeto_alvo {id, root_path, adapter_ref} '
      + '(adapter_ref absoluto na raiz da governança, null sem adapter; registered false se o id não está registrado). '
      + 'Com module, role e phase resolve referências técnicas do consumidor sem carregar skills.',
    annotations: { readOnlyHint: true, openWorldHint: false },
    inputSchema: { type: 'object', additionalProperties: false, properties: resolveProperties },
  },
];

// Estado em memória do processo: trace -> { assessment, locked }, limitado em tamanho.
const assessments = new Map();
const pendingProjectBindings = new Map();
const PROJECT_BINDING_TTL_MS = 10 * 60 * 1000;

const isRecord = (value) => Boolean(value) && typeof value === 'object' && !Array.isArray(value);
const matches = (spec, value) => (spec.type === 'integer'
  ? Number.isSafeInteger(value) && value >= spec.minimum
  : typeof value === 'string'
    && (spec.pattern ? new RegExp(spec.pattern).test(value) : Buffer.byteLength(value) <= MAX_TEXT));

function validArguments(args) {
  return isRecord(args)
    && Object.keys(args).length === Object.keys(validateProperties).length
    && Object.entries(validateProperties).every(
      ([key, spec]) => Object.hasOwn(args, key) && matches(spec, args[key]),
    );
}

function validEvidence(evidence) {
  return isRecord(evidence) && Object.entries(evidence).every(([key, value]) => (key === 'impacts'
    ? Array.isArray(value) && new Set(value).size === value.length
      && value.every((item) => IMPACTS.includes(item))
    : EVIDENCE_FLAGS.includes(key) && typeof value === 'boolean'));
}

function validStructural(scope) {
  if (!isRecord(scope) || Object.keys(scope).some((key) => !Object.hasOwn(structuralProperties, key))) return false;
  return Object.entries(scope).every(([key, value]) => {
    const property = structuralProperties[key];
    if (key === 'affected_projects') return isRecord(value) && Object.keys(value).length <= 8
      && (!Object.keys(value).length || [undefined, 'unknown', 'cross_repo'].includes(scope.kind))
      && Object.entries(value).every(([project, bounds]) => isRecord(bounds)
        && Object.keys(bounds).length === 2 && Boolean(bounds.baseline) && Boolean(bounds.allowed_files?.length)
        && Object.keys(bounds).every((field) => ['baseline', 'allowed_files'].includes(field))
        && validStructural({ project, ...bounds }));
    if (key === 'migration_batches') return Array.isArray(value) && value.length <= 8
      && value.every((batch) => isRecord(batch) && Object.keys(batch).length === 2
        && matches(property.items.properties.id, batch.id) && batch.id.length <= 48
        && Boolean(batch.target_files?.length) && validStructural({ target_files: batch.target_files }))
      && new Set(value.map((batch) => batch.id)).size === value.length;
    if (property.enum) return property.enum.includes(value);
    if (property.type === 'boolean') return typeof value === 'boolean';
    if (key === 'baseline' && value === null) return true;
    if (property.type !== 'array') return matches(property, value) && !/[\r\n]/.test(value)
      && (!property.maxLength || value.length <= property.maxLength);
    return Array.isArray(value) && value.length <= property.maxItems && new Set(value).size === value.length
      && value.every((item) => matches(property.items, item) && !/[\r\n]/.test(item) && !item.startsWith('-')
        && (key === 'endpoints' || !item.startsWith('/')) && !item.split('/').includes('..'));
  });
}

function validAssessArguments(args) {
  return isRecord(args)
    && Object.keys(args).every((key) => Object.hasOwn(assessProperties, key))
    && (args.trace === undefined || matches(token, args.trace)) && validEvidence(args.evidence)
    && (args.lifecycle_version === undefined || matches(stateRevisionSpec, args.lifecycle_version))
    && (args.expected_state_revision === undefined || matches(stateRevisionSpec, args.expected_state_revision))
    && (args.prepare_first === undefined || typeof args.prepare_first === 'boolean')
    && (args.project_binding === undefined || (args.trace && matches(revisionDigest, args.project_binding)))
    && (args.structural === undefined || validStructural(args.structural))
    && (args.requested_capability === undefined || (isRecord(args.requested_capability)
      && Object.keys(args.requested_capability).every((key) => Object.hasOwn(capabilityProperties, key))
      && matches(capabilityProperties.mode, args.requested_capability.mode)
      && typeof args.requested_capability.agent === 'string'
      && matches(token, args.requested_capability.agent.replace(/^@/, ''))
      && (args.requested_capability.step_id === undefined || matches(token, args.requested_capability.step_id))
      && (args.requested_capability.legacy_submode === undefined
        || capabilityProperties.legacy_submode.enum.includes(args.requested_capability.legacy_submode))))
    && (args.locked === undefined || typeof args.locked === 'boolean')
    && (args.workflow === undefined || (typeof args.workflow === 'string'
      && new RegExp(assessProperties.workflow.pattern).test(args.workflow)));
}

function validAssessment(value) {
  return isRecord(value)
    && PROFILES.includes(value.execution_profile)
    && RISKS.includes(value.risk_level)
    && STATUSES.includes(value.assessment_status)
    && Array.isArray(value.reason_codes) && value.reason_codes.every((code) => typeof code === 'string')
    && typeof value.policy_version === 'string'
    && (value.requested_profile === null || PROFILES.includes(value.requested_profile))
    && (value.confirmed_floor === null || RISKS.includes(value.confirmed_floor));
}

// Falha do classificador nunca resulta em perfil reduzido: STRICT provisório.
const unavailable = (reason) => ({
  execution_profile: 'STRICT', risk_level: 'UNKNOWN', assessment_status: 'PROVISIONAL',
  reason_codes: [reason], requested_profile: null, policy_version: 'unavailable', confirmed_floor: null,
});

function runClassifier(payload) {
  const python = process.env.DAC_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
  const result = spawnSync(python, ['-I', '-B', CLASSIFIER], {
    input: JSON.stringify(payload),
    encoding: 'utf8',
    timeout: CLASSIFIER_TIMEOUT_MS,
    shell: false,
    windowsHide: true,
    maxBuffer: 65536,
  });
  if (result.error || ![0, 1].includes(result.status)) return unavailable('CLASSIFIER_UNAVAILABLE');
  try {
    const parsed = JSON.parse(result.stdout);
    return validAssessment(parsed) ? parsed : unavailable('CLASSIFIER_INVALID_OUTPUT');
  } catch {
    return unavailable('CLASSIFIER_INVALID_OUTPUT');
  }
}

const profileNote = (assessment) => `Perfil: ${assessment.execution_profile}`
  + ` | Risco: ${assessment.risk_level} | Status: ${assessment.assessment_status}`;

// Diagnóstico: campo central ausente (missing) ≠ campo enviado como false (unverified).
const missingEvidence = (evidence) => CORE_FIELDS.filter((key) => (key === 'impacts'
  ? !Array.isArray(evidence.impacts) : typeof evidence[key] !== 'boolean'));
const unverifiedEvidence = (evidence) => CORE_FIELDS.filter(
  (key) => key !== 'mutates' && evidence[key] === false,
);

function audit(entry) {
  try {
    fs.mkdirSync(AUDIT_DIR, { recursive: true });
    fs.appendFileSync(path.join(AUDIT_DIR, 'profile-assessments.jsonl'), `${JSON.stringify(entry)}\n`);
  } catch {
    // Trilha diagnóstica: indisponibilidade não altera a avaliação.
  }
}

// Trace único gerado pelo servidor: o modelo não inventa data nem reaproveita sufixo fixo.
const newTrace = () => `wf-${new Date().toISOString().replace(/[-:]/g, '').replace('T', '-').slice(0, 15)}`
  + `-${randomBytes(3).toString('hex')}`;

let templates;
function loadTemplates() {
  if (templates === undefined) {
    try {
      templates = JSON.parse(fs.readFileSync(PIPELINE_TEMPLATES, 'utf8'));
    } catch {
      templates = null;
    }
  }
  return templates;
}

// Molde → pipeline: filtra por perfil mínimo e impactos; gate humano na 1ª etapa mutativa.
// Sem molde: pipeline nulo com erro explícito; o router nunca compõe etapas à mão (§ 4.3 item 6).
function pythonJson(args, payload, timeout = 10000) {
  const python = process.env.DAC_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
  const result = spawnSync(python, args, {
    cwd: GOVERNANCE_ROOT, input: JSON.stringify(payload), encoding: 'utf8',
    timeout, windowsHide: true, maxBuffer: 262144, shell: false,
  });
  if (result.error || result.status !== 0) return null;
  try { return JSON.parse(result.stdout); } catch { return null; }
}

function buildPipeline(workflow, assessment, evidence, structural, prior, locking = false,
  trace = prior?.trace, preflight = locking, requestedCapability, authorizedProject = prior?.projectBinding?.id) {
  if (runtimeFingerprint() !== RUNTIME_FINGERPRINT) {
    return { pipeline: null, pipeline_error: 'graph_runtime_restart_required' };
  }
  const loaded = loadTemplates();
  if (!loaded?.workflows) return { pipeline: null, pipeline_error: 'moldes_indisponiveis' };
  if (!Array.isArray(loaded.workflows[workflow]?.stages)) {
    return { pipeline: null, pipeline_error: 'workflow_sem_molde', workflows_com_molde: Object.keys(loaded.workflows) };
  }
  // A binding can identify a project through configuration, without discovering source files.
  if (structural?.source === 'binding' && structural.project && !resolveProject({ id: structural.project }).registered) {
    return { pipeline: null, pipeline_error: 'structural_project_not_registered' };
  }
  return pythonJson(['-I', '-B', GRAPH_POLICY], {
    templates: loaded, workflow, profile: assessment.execution_profile, impacts: evidence.impacts || [],
    scope: structural, previous_scope: prior?.structural, locked: prior?.locked,
    previous_pipeline: prior?.lastPipeline, completed: Object.fromEntries(prior?.completed || []), locking,
    workflow_trace_id: trace, preflight, requested_capability: requestedCapability, authorized_project: authorizedProject,
  }, preflight ? GRAPH_PREFLIGHT_TIMEOUT_MS : GRAPH_COMPILE_TIMEOUT_MS) || { pipeline: null, pipeline_error: 'graph_policy_unavailable' };
}

function traceStartPath(trace) {
  const digest = createHash('sha256').update(trace).digest('hex');
  return path.join(AUDIT_DIR, 'trace-starts', digest);
}

function traceStarted(trace) {
  try {
    fs.lstatSync(traceStartPath(trace));
    return true;
  } catch (error) {
    return error.code !== 'ENOENT';
  }
}

function markLifecycleTrace(trace) {
  const marker = traceStartPath(trace) + '.v1';
  try {
    fs.writeFileSync(marker, '', { flag: 'wx' });
  } catch (error) {
    if (error.code !== 'EEXIST') throw error;
  }
}

function reserveTrace(trace, lifecycle = false) {
  const target = traceStartPath(trace);
  try {
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.writeFileSync(target, '', { flag: 'wx' });
    if (lifecycle) markLifecycleTrace(trace);
    return true;
  } catch {
    return false;
  }
}

// The local database owns only step transitions. The Python policy and the host's
// tool permissions remain independent of this store.
const LIFECYCLE_VERSION = 1;
const TRACE_PREFIX = 'wfl1-';
const STATE_LIMIT = 64 * 1024 * 1024;
const RECORD_LIMIT = 256 * 1024;
const STATE_DIR = process.env.DAC_RECEIPT_STATE_DIR || path.join(
  process.env.DAC_AUDIT_DIR || path.resolve(GOVERNANCE_ROOT, '.context'), 'governance-receipt',
);
const STATE_FILE = path.join(STATE_DIR, 'state.sqlite3');
const RETENTION_MS = 30 * 24 * 60 * 60 * 1000;
let stateDatabase;

function lifecycleDatabase(create = false) {
  if (stateDatabase) return stateDatabase;
  if (!create && !fs.existsSync(STATE_FILE)) return null;
  const { DatabaseSync } = require('node:sqlite');
  fs.mkdirSync(STATE_DIR, { recursive: true, mode: 0o700 });
  const db = new DatabaseSync(STATE_FILE);
  try {
    db.exec('PRAGMA busy_timeout=1500; PRAGMA synchronous=FULL');
    const version = db.prepare('PRAGMA user_version').get().user_version;
    if (version === 0) {
      db.exec(`BEGIN IMMEDIATE;
        CREATE TABLE IF NOT EXISTS workflow_step_state (
          trace TEXT PRIMARY KEY, revision INTEGER NOT NULL, snapshot TEXT NOT NULL,
          digest TEXT NOT NULL, finished_at INTEGER
        ) STRICT;
        PRAGMA user_version=1;
        COMMIT;`);
    } else if (version !== LIFECYCLE_VERSION) {
      throw new Error('Unsupported state schema');
    }
    const pageSize = db.prepare('PRAGMA page_size').get().page_size;
    db.exec(`PRAGMA max_page_count=${Math.floor(STATE_LIMIT / pageSize)}`);
    if (process.platform !== 'win32') fs.chmodSync(STATE_FILE, 0o600);
    stateDatabase = db;
    return db;
  } catch (error) {
    db.close();
    throw error;
  }
}

function loadWorkflowState(trace, explicitLifecycle = false) {
  if (!trace) return undefined;
  const legacy = assessments.get(trace);
  if (legacy) return legacy;
  const versioned = trace.startsWith(TRACE_PREFIX) || fs.existsSync(traceStartPath(trace) + '.v1');
  if (!versioned && !(explicitLifecycle && traceStarted(trace))) return undefined;
  const row = lifecycleDatabase()?.prepare(
    'SELECT revision, snapshot, digest FROM workflow_step_state WHERE trace = ?',
  ).get(trace);
  if (!row) return undefined;
  const snapshot = JSON.parse(row.snapshot);
  if (snapshot.trace !== trace || snapshot.lifecycleVersion !== LIFECYCLE_VERSION
      || snapshot.stateRevision !== row.revision || canonicalDigest(snapshot) !== row.digest
      || !Array.isArray(snapshot.completed) || !isRecord(snapshot.history)
      || snapshot.pipeline && canonicalDigest(snapshot.pipeline) !== snapshot.pipelineRevision) {
    throw new Error('Invalid workflow state');
  }
  // Older registered bindings used an untyped start marker. Only a validated v1 row
  // reached through an explicit v1 operation can promote that marker.
  if (!versioned) markLifecycleTrace(trace);
  return { ...snapshot, completed: new Map(snapshot.completed) };
}

function persistWorkflowState(next, previous) {
  const stateRevision = (previous?.stateRevision ?? 0) + 1;
  const snapshot = JSON.parse(JSON.stringify({
    ...next, stateRevision, completed: [...next.completed],
    finishedAt: next.attempt || next.replanRequired || next.pendingScope ? undefined : next.finishedAt,
  }));
  const payload = JSON.stringify(snapshot);
  if (Buffer.byteLength(payload, 'utf8') > RECORD_LIMIT) return 'trace_state_limit';
  const digest = canonicalDigest(snapshot);
  const db = lifecycleDatabase(!previous);
  if (!db) return 'trace_authority_unavailable';
  if (previous) {
    const written = db.prepare(`UPDATE workflow_step_state
      SET revision = ?, snapshot = ?, digest = ?, finished_at = ?
      WHERE trace = ? AND revision = ?`).run(
      stateRevision, payload, digest, snapshot.finishedAt ?? null, next.trace, previous.stateRevision,
    );
    if (written.changes !== 1) return 'state_revision_mismatch';
  } else {
    db.exec('BEGIN IMMEDIATE');
    try {
      db.prepare("DELETE FROM workflow_step_state WHERE finished_at < ? AND json_valid(snapshot) AND json_extract(snapshot, '$.attempt') IS NULL")
        .run(Date.now() - RETENTION_MS);
      if (db.prepare('SELECT count(*) AS count FROM workflow_step_state').get().count >= 1024) {
        db.exec('ROLLBACK');
        return 'trace_state_limit';
      }
      db.prepare(`INSERT INTO workflow_step_state (trace, revision, snapshot, digest)
        VALUES (?, ?, ?, ?)`).run(next.trace, stateRevision, payload, digest);
      db.exec('COMMIT');
    } catch (error) {
      db.exec('ROLLBACK');
      throw error;
    }
  }
  next.stateRevision = stateRevision;
  return null;
}

function candidateReceipt(stored, next) {
  const stage = stored.pipeline.etapas.find((entry) => entry.step_id === next.step_id);
  const requirements = receiptRequirements(stored, stage, next.agent);
  const receipt_template = buildReceiptTemplate(stored, stored.trace, next, requirements);
  return { receipt_template, receipt_yaml: formatReceiptYamlTemplate(receipt_template, requirements) };
}

function lifecycleFields(stored) {
  return {
    lifecycle_version: LIFECYCLE_VERSION,
    ...(needsFastRecheck(stored) ? { profile_recheck_required: true } : {}),
    policy_revision: stored.policyRevision,
    pipeline_revision: stored.pipelineRevision,
    state_revision: stored.stateRevision,
  };
}

function lifecycleFailure(reasonCode) {
  return { canAdvance: false, can_invoke: false, status: 'blocked', reasonCode };
}

function preparedDispatch(stored, next) {
  return {
    ...lifecycleFields(stored),
    next_dispatch: next,
    ...candidateReceipt(stored, next),
    ...(stored.attempt ? {
      dispatch_id: stored.attempt.dispatchId, step_attempt_id: stored.attempt.id,
    } : {}),
  };
}

function assess({ trace: suppliedTrace, evidence, locked = false, workflow, structural,
  lifecycle_version: version, expected_state_revision: revision, prepare_first: prepareFirst = false,
  project_binding: proof, requested_capability: requestedCapability }) {
  const trace = suppliedTrace || (version === LIFECYCLE_VERSION ? TRACE_PREFIX + randomUUID() : newTrace());
  const previous = suppliedTrace ? loadWorkflowState(trace, version === LIFECYCLE_VERSION) : undefined;
  const pending = pendingProjectBindings.get(trace);
  if (version !== undefined && (version !== LIFECYCLE_VERSION || !workflow ||
      (suppliedTrace && !previous && !pending) || previous && previous.lifecycleVersion !== version)) {
    return { trace, pipeline: null, pipeline_error: 'lifecycle_version_mismatch' };
  }
  const lifecycle = version === LIFECYCLE_VERSION || previous?.lifecycleVersion === LIFECYCLE_VERSION;
  if (prepareFirst && (!lifecycle || previous)) {
    return { trace, pipeline: null, pipeline_error: 'initial_preparation_requires_new_lifecycle_trace' };
  }
  if (lifecycle && previous && (revision !== undefined || previous.replanRequired) && revision !== previous.stateRevision) {
    return { trace, pipeline: null, pipeline_error: 'state_revision_mismatch', ...lifecycleFields(previous) };
  }
  if (lifecycle && previous?.replanRequired && locked) {
    return { trace, pipeline: null, pipeline_error: 'replan_required_before_lock', ...lifecycleFields(previous) };
  }
  if (lifecycle && previous?.attempt) {
    return { trace, pipeline: null, pipeline_error: 'step_attempt_active', ...lifecycleFields(previous) };
  }
  if (lifecycle) {
    try { lifecycleDatabase(true); } catch {
      return { trace, pipeline: null, pipeline_error: 'lifecycle_store_unavailable' };
    }
  }
  if (proof !== undefined || pending) {
    if (!workflow || previous || !pending || proof !== pending.proof) {
      return { trace, pipeline: null, pipeline_error: 'project_binding_invalid' };
    }
    if (pending.expires <= Date.now()) {
      pendingProjectBindings.delete(trace);
      return { trace, pipeline: null, pipeline_error: 'project_binding_expired' };
    }
  }
  const binding = previous?.projectBinding || pending;
  if (binding && !currentProjectBinding(binding)) {
    return { trace, pipeline: null, pipeline_error: 'project_binding_changed' };
  }
  if ((binding && structural?.project && structural.project !== binding.id)
      || (previous?.pendingScope?.project && structural?.project
          && previous.pendingScope.project !== structural.project)) {
    return { trace, pipeline: null, pipeline_error: 'structural_project_changed' };
  }
  if (!previous && !pending && (locked || suppliedTrace && (
    trace.startsWith(TRACE_PREFIX) ||
    traceStarted(trace) || /^wf-[0-9]{8}-[0-9]{6}-[a-f0-9]{6}$/.test(trace)
  ))) {
    return { trace, pipeline: null, pipeline_error: 'trace_authority_unavailable' };
  }
  const templates = lifecycle && !previous && !pending && !locked && !structural?.project
    && runtimeFingerprint() === RUNTIME_FINGERPRINT ? loadTemplates() : null;
  const bundled = Array.isArray(templates?.workflows[workflow]?.stages)
    && (workflow !== 'WORKFLOW-BUG-FIX' || structural?.kind)
    ? pythonJson(['-I', '-B', GRAPH_POLICY], {
      action: 'assess_dispatch', templates, workflow, evidence, impacts: evidence.impacts || [],
      scope: structural, workflow_trace_id: trace, requested_capability: requestedCapability,
    }, GRAPH_COMPILE_TIMEOUT_MS) : null;
  const lockedNow = locked || Boolean(previous?.riskLocked || previous?.locked);
  const lastUsable = previous?.assessment.policy_version === 'unavailable'
    ? previous.retainedRiskAssessment : previous?.assessment;
  const bundleValid = validAssessment(bundled?.assessment) && isRecord(bundled.compiled);
  const assessment = bundleValid ? bundled.assessment : runClassifier(lastUsable
    ? { evidence, previous: lastUsable, operation_locked: lockedNow }
    : { evidence });
  const effectiveWorkflow = previous?.workflow && (previous.locked || previous.replanRequired || previous.completed.size)
    ? previous.workflow : workflow || previous?.workflow;
  const prior = previous?.workflow === effectiveWorkflow ? previous : undefined;
  const scope = binding || prior?.pendingScope || prior?.replanRequired
    ? { ...prior?.structural, ...structural, ...prior?.pendingScope } : structural;
  if (prior?.replanRequired) delete scope.plan_ref;
  if (binding) {
    scope.project = binding.id;
    scope.source = prior?.pendingScope?.source || prior?.structural?.source || 'binding';
  }
  if (prior?.pendingScope?.kind && structural?.kind !== prior.pendingScope.kind) delete scope.non_code_basis;
  if (effectiveWorkflow === 'WORKFLOW-BUG-FIX' && !prior?.structural && !scope?.project && !scope?.kind) {
    return { trace, pipeline: null, pipeline_error: 'structural_scope_required' };
  }
  const incompatibleWorkflow = workflow && effectiveWorkflow !== workflow;
  const { normalized_scope, completed, ...compiled } = incompatibleWorkflow
    ? { pipeline: null, pipeline_error: 'workflow_locked' }
    : bundleValid ? bundled.compiled
      : effectiveWorkflow ? buildPipeline(effectiveWorkflow, assessment, evidence, scope, prior,
      locked && !prior?.locked, trace, locked || Boolean(prior?.locked), requestedCapability, binding?.id) : {};
  const versioned = compiled.pipeline?.agent_mode_contract !== undefined;
  if (lifecycle && (!compiled.pipeline || !versioned || assessment.policy_version === 'unavailable')) {
    return { trace, ...assessment, pipeline: null, pipeline_error: compiled.pipeline_error || 'lifecycle_pipeline_unavailable' };
  }
  if (versioned && !previous?.traceReserved && !reserveTrace(trace, lifecycle)) {
    return { trace, pipeline: null, pipeline_error: 'trace_authority_unavailable' };
  }
  if (pending && !compiled.pipeline) return { trace, ...assessment, ...compiled };
  if (pending) pendingProjectBindings.delete(trace);
  const lockAccepted = Boolean(previous?.locked) || locked && (!effectiveWorkflow || Boolean(compiled.pipeline));
  const pipelineRevision = compiled.pipeline ? canonicalDigest(compiled.pipeline) : undefined;
  const stored = {
    assessment, evidence, trace, locked: lockAccepted, workflow: effectiveWorkflow,
    ...(lockedNow && lastUsable && assessment.policy_version === 'unavailable'
      ? { retainedRiskAssessment: lastUsable } : {}),
    traceReserved: Boolean(previous?.traceReserved || versioned),
    ...(binding ? { projectBinding: { id: binding.id, fingerprint: binding.fingerprint } } : {}),
    structural: normalized_scope ?? prior?.structural, pipeline: compiled.pipeline, pipelineRevision,
    pipelineError: compiled.pipeline_error,
    lastPipeline: compiled.pipeline || prior?.lastPipeline,
    preparedStep: lockAccepted && compiled.pipeline?.etapas.find((item) =>
      !compiled.completed_step_ids?.includes(item.step_id))?.step_id,
    pendingScope: compiled.pipeline ? undefined : prior?.pendingScope,
    completed: completed ? new Map(Object.entries(completed)) : prior?.completed || new Map(),
    ...(lifecycle ? { lifecycleVersion: LIFECYCLE_VERSION, policyRevision: RUNTIME_FINGERPRINT,
      riskLocked: lockedNow, history: previous?.history || {}, finishedAt: previous?.finishedAt,
      fastProfileRechecked: Boolean(previous && revision === previous.stateRevision
        && !previous.replanRequired && (needsFastRecheck(previous)
          || previous.fastProfileRechecked && canonicalDigest(previous.evidence) === canonicalDigest(evidence)
            && previous.pipelineRevision === pipelineRevision)) } : {}),
  };
  const computed = lifecycle && effectiveWorkflow ? graphDispatch(stored, undefined,
    bundleValid ? bundled.projection : undefined) : undefined;
  if (prepareFirst && canAutoPrepare(stored, computed?.next_dispatch)) {
    reserveLifecycleStep(stored, computed.next_dispatch);
  }
  if (lifecycle) {
    const failure = persistWorkflowState(stored, previous);
    if (failure) return { trace, pipeline: null, pipeline_error: failure };
  } else {
    assessments.delete(trace);
    assessments.set(trace, stored);
    while (assessments.size > MAX_TRACES) assessments.delete(assessments.keys().next().value);
  }
  const before = previous ? PROFILES.indexOf(previous.assessment.execution_profile) : null;
  const after = PROFILES.indexOf(assessment.execution_profile);
  let change = 'unchanged';
  if (before === null) change = 'initial';
  else if (after > before) change = 'raised';
  else if (after < before) change = 'lowered';
  const result = {
    trace, ...assessment, profile_note: profileNote(assessment), locked: lockAccepted, change,
    ...(pipelineRevision ? { pipeline_revision: pipelineRevision } : {}),
    ...(binding ? { project_binding_source: 'registered_project', target_project: binding.id } : {}),
    evidence_received: evidence, missing_evidence: missingEvidence(evidence),
    unverified_evidence: unverifiedEvidence(evidence),
    ...(effectiveWorkflow ? { workflow: effectiveWorkflow, runtime_fingerprint: RUNTIME_FINGERPRINT, ...compiled } : {}),
  };
  const { pipeline, ...diagnostics } = result;
  const projected = computed || (effectiveWorkflow ? graphDispatch(stored) : {});
  audit({ ts: new Date().toISOString(), tool: ASSESS, ...diagnostics,
    requested_agent_mode: requestedCapability?.mode,
    routed_agent_mode: pipeline?.selected_capability?.mode,
    dispatched_agent_mode: projected.next_dispatch?.agent_mode,
    step_id: projected.next_dispatch?.step_id,
    handoff_seq: projected.next_dispatch?.handoff_seq,
    agent_mode_contract: projected.next_dispatch?.agent_mode_contract,
  });
  return { ...result, ...(lifecycle ? lifecycleFields(stored) : {}),
    ...(projected.next_dispatch ? stored.attempt ? {
      ...preparedDispatch(stored, projected.next_dispatch), advance_status: 'prepared',
    } : { next_dispatch: projected.next_dispatch, ...candidateReceipt(stored, projected.next_dispatch),
      ...(lifecycle ? { advance_status: 'candidate' } : {}) } : {}),
    ...(projected.reasonCode ? { graph_context_error: projected.reasonCode } : {}) };
}

function loadProjects() {
  if (!requestMemo) return readProjects();
  if (!Object.hasOwn(requestMemo, 'projects')) requestMemo.projects = readProjects();
  return requestMemo.projects;
}

function readProjects() {
  const python = process.env.DAC_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
  const reader = path.join(GOVERNANCE_ROOT, 'deploy', 'local-chat-gateway', 'src', 'local_chat_gateway', 'project_overlay.py');
  const result = spawnSync(python, ['-B', '-X', 'utf8', reader, PROJECTS_FILE], {
    encoding: 'utf8', timeout: 15000, windowsHide: true,
  });
  if (result.status !== 0) return null;
  try {
    const projects = JSON.parse(result.stdout);
    return Array.isArray(projects) ? projects : null;
  } catch {
    return null;
  }
}

const MOTIVOS_BLOCKED = ['artefato_nao_gravado', 'aguarda_confirmacao', 'alvo_divergente'];

const technicalCache = new Map();
let technicalCacheBytes = 0;

function technicalManifestCurrent(manifest, projectRoot) {
  if (!isRecord(manifest) || manifest.version !== 1 || !Array.isArray(manifest.files)
      || manifest.files.length > 160 || !Array.isArray(manifest.stack_manifests)) return false;
  try {
    const manifests = fs.readdirSync(path.join(GOVERNANCE_ROOT, '.github', 'instructions', 'stack-contexts'))
      .filter((name) => name.endsWith('.yaml')).sort();
    if (canonicalDigest(manifests) !== canonicalDigest([...manifest.stack_manifests].sort())) return false;
    for (const { scope, path: name, sha256 } of manifest.files) {
      const base = scope === 'project' ? projectRoot : scope === 'governance' ? GOVERNANCE_ROOT : null;
      if (!base || typeof name !== 'string' || path.isAbsolute(name) || name.split(/[\\/]/).includes('..')) return false;
      const target = path.resolve(base, name);
      let resolved;
      try { resolved = fs.realpathSync(target); } catch (error) {
        if (error.code === 'ENOENT' && sha256 === null) continue;
        return false;
      }
      const relative = path.relative(fs.realpathSync(base), resolved);
      if (relative === '..' || relative.startsWith('..' + path.sep) || path.isAbsolute(relative)) return false;
      const stat = fs.statSync(resolved);
      if (!stat.isFile()) {
        if (sha256 === null) continue;
        return false;
      }
      if (stat.size > 8_000_000 || !matches(revisionDigest, sha256)
          || createHash('sha256').update(fs.readFileSync(resolved)).digest('hex') !== sha256) return false;
    }
    return true;
  } catch {
    return false;
  }
}

function technicalCached(key, root) {
  const entry = technicalCache.get(key);
  if (!entry) return null;
  if (entry.expires > Date.now() && technicalManifestCurrent(entry.value.dependency_manifest, root)) {
    return structuredClone(entry.value);
  }
  technicalCache.delete(key);
  technicalCacheBytes -= entry.bytes;
  return null;
}

function rememberTechnical(key, value) {
  const bytes = Buffer.byteLength(JSON.stringify(value));
  if (bytes > 64 * 1024 || technicalCache.has(key)) return;
  technicalCache.set(key, { value: structuredClone(value), bytes, expires: Date.now() + 15 * 60 * 1000 });
  technicalCacheBytes += bytes;
  while (technicalCache.size > 64 || technicalCacheBytes > 4 * 1024 * 1024) {
    const oldest = technicalCache.keys().next().value;
    technicalCacheBytes -= technicalCache.get(oldest).bytes;
    technicalCache.delete(oldest);
  }
}

function currentTechnicalPhases(delivery, root, primaryPhase) {
  const phases = {};
  const manifests = {};
  const history = { ...delivery.history };
  for (const [phase, digest] of Object.entries(delivery.phases || {})) {
    const manifest = delivery.manifests?.[phase];
    if (technicalManifestCurrent(manifest, root)) {
      phases[phase] = digest;
      manifests[phase] = manifest;
    } else {
      history[digest] = { phase, manifest_digest: manifest ? canonicalDigest(manifest) : null };
    }
  }
  return { ...delivery, phases, manifests, history, digest: phases[primaryPhase] };
}

function resolveTechnicalContext(project, args) {
  const stored = loadWorkflowState(args.trace, args.step_attempt_id !== undefined);
  const lifecycle = stored?.lifecycleVersion === LIFECYCLE_VERSION;
  if (lifecycle && (!stored.attempt || stored.attempt.id !== args.step_attempt_id
      || stored.attempt.status === 'suspended')) {
    return { context_status: 'blocked', reason: 'technical_attempt_mismatch' };
  }
  const projected = args.trace === undefined ? undefined : graphDispatch(stored).next_dispatch;
  const dispatch = lifecycle ? selectDispatchAgent(projected, stored.attempt.agent) : projected;
  if (lifecycle && (!dispatch || dispatch.agent !== '@' + args.role
      || canonicalDigest(dispatch) !== stored.attempt.dispatchId)) {
    return { context_status: 'blocked', reason: 'technical_dispatch_mismatch' };
  }
  const rule = dispatch?.technical_context?.['@' + args.role];
  if (args.trace !== undefined && (!stored || !dispatch || dispatch.step_id !== args.step_id
    || ![dispatch.agent, ...dispatch.alternativas].includes('@' + args.role)
    || dispatch.agent_modes?.['@' + args.role] !== args.mode
    || (rule?.project ?? stored.structural?.project) !== args.id
    || (rule
      ? ![...rule.phases, 'entrada', 'contexto'].includes(args.phase)
      : args.phase !== (args.role === 'arch-advisor' ? 'parecer' : 'autoria')))) {
    return { context_status: 'blocked', reason: 'technical_dispatch_mismatch' };
  }
  if (rule && !(rule.target_files.length || rule.target_modules.length)) {
    return { context_status: 'blocked', reason: 'technical_module_unbound' };
  }
  const recorded = stored?.technicalDelivery;
  const matchingDelivery = recorded?.step === args.step_id && recorded?.role === '@' + args.role
    && recorded?.module === args.module && recorded?.mode === args.mode;
  const previousDelivery = matchingDelivery && (!lifecycle || recorded.attemptId === stored.attempt.id)
    ? recorded : null;
  const prior = lifecycle && previousDelivery
    ? currentTechnicalPhases(previousDelivery, project.path_externo, rule?.phase ?? args.phase) : previousDelivery;
  if (rule && args.phase === 'resultado' && rule.phases.some((phase) => phase !== 'resultado' && !prior?.phases[phase])) {
    return { context_status: 'blocked', reason: 'technical_phase_prerequisite_missing' };
  }
  if (rule && [rule.phase, 'contexto'].includes(args.phase) && !prior?.phases.seguranca) {
    return { context_status: 'blocked', reason: 'technical_phase_prerequisite_missing' };
  }
  if (!project.path_externo || !path.isAbsolute(project.path_externo)) {
    return { context_status: 'blocked', reason: 'registered_root_unavailable' };
  }
  const root = project.path_externo;
  const python = process.env.DAC_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
  const command = ['-I', '-B', CONTEXT_RESOLVER, '--github-dir', path.join(GOVERNANCE_ROOT, '.github'),
    '--project-root', root, '--module', path.resolve(root, args.module), '--project', args.id,
    '--role', args.role, '--phase', args.phase];
  if (args.mode) command.push('--mode', args.mode);
  if (project.stack && /^[a-z0-9-]{1,100}$/.test(project.stack)) command.push('--declared-stack', project.stack);
  if (project.adapter_local) command.push('--bound-adapter', project.adapter_local);
  for (const skill of args.contextual_skills || []) command.push('--contextual-skill', skill);
  if (args.load_required) command.push('--load-required');
  if (dispatch) command.push('--trace', args.trace, '--step-id', args.step_id);
  if (rule) command.push('--dispatch-scope', JSON.stringify(rule));
  if (lifecycle) command.push('--attempt-id', stored.attempt.id);
  const key = lifecycle ? canonicalDigest([stored.policyRevision, stored.projectBinding, args]) : undefined;
  const cached = key ? technicalCached(key, root) : null;
  const result = cached ? { status: 0 } : spawnSync(python, command, {
    encoding: 'utf8', timeout: CLASSIFIER_TIMEOUT_MS, shell: false, windowsHide: true, maxBuffer: 65536,
  });
  if (result.error || ![0, 2].includes(result.status)) {
    return { context_status: 'blocked', reason: 'context_resolver_unavailable' };
  }
  try {
    const value = cached || JSON.parse(result.stdout);
    if (result.status === 2 && isRecord(value) && typeof value.context_status === 'string') return value;
    if (result.status === 0 && value.project === args.id && value.role === args.role) {
      if (dispatch) {
        const targets = stored.structural?.target_files || [];
        const prefix = value.module === '.' ? '' : value.module + '/';
        if (targets.length && !targets.every((target) => target === value.module || target.startsWith(prefix))) {
          return { context_status: 'blocked', reason: 'technical_module_mismatch' };
        }
        if (typeof value.technical_context_digest !== 'string') {
          return { context_status: 'blocked', reason: 'technical_delivery_unavailable' };
        }
        if (rule && (value.module !== args.module || value.mode !== rule.mode || value.phase !== args.phase)) {
          return { context_status: 'blocked', reason: 'technical_delivery_mismatch' };
        }
        if (lifecycle && (value.step_attempt_id !== stored.attempt.id
            || !technicalManifestCurrent(value.dependency_manifest, root))) {
          return { context_status: 'blocked', reason: 'technical_dependencies_changed' };
        }
        const testOrder = ['test-first', 'test-last'].includes(value.test_order) ? value.test_order : prior?.testOrder;
        stored.technicalDelivery = {
          step: args.step_id, role: '@' + args.role, module: value.module, mode: value.mode,
          project: args.id, phases: { ...prior?.phases, [args.phase]: value.technical_context_digest },
          ...(testOrder ? { testOrder } : {}),
          digest: args.phase === (rule?.phase ?? args.phase) ? value.technical_context_digest : prior?.digest,
          ...(lifecycle ? { attemptId: stored.attempt.id,
            manifests: { ...prior?.manifests, [args.phase]: value.dependency_manifest },
            history: prior?.history || {} } : {}),
        };
        if (lifecycle) {
          if (key && !cached) rememberTechnical(key, value);
          if (!previousDelivery || canonicalDigest(previousDelivery) !== canonicalDigest(stored.technicalDelivery)) {
            stored.attempt.hydratedThrough = stored.stateRevision + 1;
            const failure = persistWorkflowState(stored, stored);
            if (failure) return { context_status: 'blocked', reason: failure };
          }
          value.state_revision = stored.stateRevision;
          value.delivery_status = 'prepared';
        }

        audit({ ts: new Date().toISOString(), tool: RESOLVE, trace: args.trace,
          step_id: args.step_id, agent: '@' + args.role, technical_context_digest: value.technical_context_digest,
          context_status: 'prepared' });
      }
      return { context_status: 'resolved', ...value };
    }
  } catch { /* Saídas não estruturadas não são evidência. */ }
  return { context_status: 'blocked', reason: 'context_resolver_invalid_output' };
}

function currentProjectBinding(binding) {
  const registered = loadProjects()?.find((project) => project.id === binding.id);
  return Boolean(registered && canonicalDigest(registered) === binding.fingerprint);
}
function resolveProject(args = {}, issueBinding = false) {
  const { id, module } = args;
  const projects = loadProjects();
  if (!projects) return { available: false, reasonCode: 'projects_file_unavailable', projects: [] };
  if (id === undefined) {
    return { available: true, projects: projects.map((p) => ({
      id: p.id, name: p.name ?? null, tipo: p.tipo ?? null, descricao: (p.descricao ?? '').slice(0, 160),
    })) };
  }
  const found = projects.find((p) => p.id === id);
  if (!found) {
    return { available: true, registered: false, projeto_alvo: null, projects: projects.map((p) => p.id) };
  }
  const result = { available: true, registered: true, projeto_alvo: {
    id, root_path: found.path_externo ?? null,
    // Absoluto: o adapter vive na governança, não no projeto-alvo (caso B).
    adapter_ref: found.adapter_local ? path.resolve(GOVERNANCE_ROOT, found.adapter_local) : null,
  } };
  if (module !== undefined) {
    result.technical_context = resolveTechnicalContext(found, args);
  } else if (issueBinding) {
    let trace = newTrace();
    while (pendingProjectBindings.has(trace) || assessments.has(trace)) trace = newTrace();
    const proof = randomBytes(32).toString('hex');
    pendingProjectBindings.set(trace, {
      id, proof, expires: Date.now() + PROJECT_BINDING_TTL_MS, fingerprint: canonicalDigest(found),
    });
    while (pendingProjectBindings.size > MAX_TRACES) pendingProjectBindings.delete(pendingProjectBindings.keys().next().value);
    result.project_binding = { trace, project_binding: proof };
  }
  return result;
}

function validResolveArguments(args) {
  if (!isRecord(args) || !Object.keys(args).every((key) => Object.hasOwn(resolveProperties, key))) return false;
  if (args.id !== undefined && !matches(resolveProperties.id, args.id)) return false;
  if (args.step_attempt_id !== undefined && (!args.trace || !matches(token, args.step_attempt_id))) return false;
  if ((args.trace !== undefined || args.step_id !== undefined)
    && (!matches(token, args.trace) || !matches(token, args.step_id) || args.load_required !== true)) return false;
  if (args.module === undefined && args.role === undefined && args.phase === undefined && args.mode === undefined && args.contextual_skills === undefined && args.load_required === undefined) {
    return true;
  }
  if (!args.id || !DELIVERY_ROLES.includes(args.role) || !matches(resolveProperties.phase, args.phase)
    || (args.mode !== undefined && !matches(resolveProperties.mode, args.mode))) return false;
  if (args.contextual_skills !== undefined && (!Array.isArray(args.contextual_skills)
    || args.contextual_skills.length > 8 || new Set(args.contextual_skills).size !== args.contextual_skills.length
    || !args.contextual_skills.every((skill) => matches(resolveProperties.contextual_skills.items, skill)))) return false;
  if (args.load_required !== undefined && typeof args.load_required !== 'boolean') return false;
  if (typeof args.module !== 'string' || args.module.length > 512) return false;
  return args.module === '.' || args.module.split('/').every((part) => part
    && part !== '..' && part !== '.' && !part.includes('\\') && !part.includes(':')
    && !Array.from(part).some((char) => char.charCodeAt(0) < 32));

}

function normalizeGraphDispatch(result, stage, trace, page) {
  if (!isRecord(result)) return { reasonCode: 'graph_context_unavailable' };
  const next = result.next_dispatch;
  for (const reason of [result.reasonCode, result.pipeline_error, next?.reasonCode]) {
    if (reason !== undefined) {
      return { reasonCode: typeof reason === 'string' && reason.trim() ? reason : 'graph_context_invalid' };
    }
  }
  if (page) {
    return result.evidence_id === page.evidence_id ? result : { reasonCode: 'graph_context_invalid' };
  }
  const alternatives = stage.alternativas ?? [];
  if (!isRecord(next) || !matches(token, next.step_id) || next.step_id !== stage.step_id
      || next.trace !== trace || !Number.isSafeInteger(next.n) || next.n < 1 || next.n !== stage.n
      || !matches(validateProperties.agent, next.agent) || next.agent !== stage.agent
      || typeof next.gate !== 'string' || !next.gate || next.gate !== stage.gate
      || next.mutates !== (stage.mutates === true) || next.effect_class !== stage.effect_class
      || !Array.isArray(alternatives) || !Array.isArray(next.alternativas)
      || next.alternativas.length !== alternatives.length
      || !next.alternativas.every((agent, i) => matches(validateProperties.agent, agent) && agent === alternatives[i])
      || !isRecord(next.structural_context)) {
    return { reasonCode: 'graph_context_invalid' };
  }
  if (stage.agent_mode_contract !== undefined
      && (next.agent_mode_contract !== stage.agent_mode_contract || !matches(capabilityProperties.mode, next.agent_mode)
          || next.agent_mode !== stage.agent_mode || next.handoff_seq !== stage.n)) {
    return { reasonCode: 'graph_context_invalid' };
  }
  return { next_dispatch: next };
}

const projectionCache = new Map();
let projectionCacheBytes = 0;
function getProjection(key) {
  const cached = projectionCache.get(key);
  if (!cached) return undefined;
  projectionCache.delete(key);
  if (cached.expires > Date.now()) {
    projectionCache.set(key, cached);
    return cached.result;
  }
  projectionCacheBytes -= cached.bytes;
  return undefined;
}

function rememberProjection(key, result) {
  if (!result.next_dispatch) return;
  const bytes = Buffer.byteLength(JSON.stringify(result));
  if (bytes > 64 * 1024) return;
  projectionCache.set(key, { result, bytes, expires: Date.now() + 15 * 60 * 1000 });
  projectionCacheBytes += bytes;
  while (projectionCache.size > 512 || projectionCacheBytes > 32 * 1024 * 1024) {
    const oldest = projectionCache.keys().next().value;
    projectionCacheBytes -= projectionCache.get(oldest).bytes;
    projectionCache.delete(oldest);
  }
}

function graphDispatch(stored, page, precomputed) {
  if (!stored) return { reasonCode: page ? 'graph_evidence_not_dispatched' : 'trace_authority_unavailable' };
  if (stored.projectBinding && !currentProjectBinding(stored.projectBinding)) return { reasonCode: 'project_binding_changed' };
  if (stored.lifecycleVersion && stored.policyRevision !== RUNTIME_FINGERPRINT) {
    return { reasonCode: 'graph_revalidation_required' };
  }
  if (stored.pendingScope || stored.replanRequired) return { reasonCode: 'structural_replan_required' };
  if (!stored.pipeline) return { reasonCode: stored.pipelineError || 'trace_authority_unavailable' };
  if (runtimeFingerprint() !== RUNTIME_FINGERPRINT) return { reasonCode: 'graph_runtime_restart_required' };
  if (stored.pipeline.graph_revalidation_required) return { reasonCode: 'graph_revalidation_required' };
  const stages = stored.pipeline.etapas;
  if (!Array.isArray(stages) || !stages.every((stage) => isRecord(stage)
      && matches(token, stage.step_id) && Number.isSafeInteger(stage.n) && stage.n > 0)) {
    return { reasonCode: 'graph_policy_invalid' };
  }
  const stage = pendingPipelineStage(stored, stages);
  if (page && stage?.step_id !== page.step_id) return { reasonCode: 'graph_evidence_not_dispatched' };
  if (!stage) return { noPendingStage: true };
  // Only a projection with no project, graph or technical input can outlive this request.
  const pure = stored.lifecycleVersion && !page && !stored.projectBinding && !stored.structural?.project
    && stored.pipeline.etapas.every((item) => !item.graph_requirement && !item.technical_context && !hasPossibleStageEffect(item));
  const key = pure ? canonicalDigest([RUNTIME_FINGERPRINT, stored.trace,
    stored.pipelineRevision, stage.step_id, [...stored.completed.keys()]]) : undefined;
  const cached = key ? getProjection(key) : undefined;
  if (cached) return cached;
  const result = precomputed || pythonJson(['-I', '-B', GRAPH_POLICY], {
    action: 'dispatch_context', pipeline: stored.pipeline, completed: Object.fromEntries(stored.completed),
    stage, trace: stored.trace, ...(page ? { evidence_id: page.evidence_id, offset: page.offset } : {}),
  }, CLASSIFIER_TIMEOUT_MS);
  const normalized = normalizeGraphDispatch(result, stage, stored.trace, page);
  if (key) rememberProjection(key, normalized);
  return normalized;
}

function selectDispatchAgent(next, requestedAgent) {
  if (!next || requestedAgent === undefined || requestedAgent === next.agent) return next;
  if (!next.alternativas.includes(requestedAgent) || !matches(capabilityProperties.mode, next.agent_modes?.[requestedAgent])) {
    return undefined;
  }
  return { ...next, agent: requestedAgent, agent_mode: next.agent_modes[requestedAgent] };
}

function readDispatchProjection(args) {
  if (args.dispatch_query !== true || !matches(token, args.trace)
      || Object.keys(args).some((key) => !['trace', 'dispatch_query', 'expected_pipeline_revision', 'requested_agent'].includes(key))
      || (args.requested_agent !== undefined && !matches(validateProperties.agent, args.requested_agent))
      || (Object.hasOwn(args, 'expected_pipeline_revision')
          && !matches(revisionDigest, args.expected_pipeline_revision))) {
    return null;
  }
  const response = { trace: args.trace, can_invoke: false };
  const stored = loadWorkflowState(args.trace);
  if (stored?.lifecycleVersion) Object.assign(response, lifecycleFields(stored));
  if (stored?.pipelineRevision) response.pipeline_revision = stored.pipelineRevision;
  if (stored?.pipelineRevision && args.expected_pipeline_revision !== undefined
      && args.expected_pipeline_revision !== stored.pipelineRevision) {
    return { ...response, status: 'blocked', reasonCode: 'pipeline_revision_mismatch' };
  }
  if (stored?.attempt) return { ...response, status: 'reconciliation_required', attempt_state: attemptSnapshot(stored) };
  const projected = graphDispatch(stored);
  if (projected.reasonCode) return { ...response, status: 'blocked', reasonCode: projected.reasonCode };
  if (projected.noPendingStage) return { ...response, status: 'no_pending_stage' };
  const next = selectDispatchAgent(projected.next_dispatch, args.requested_agent);
  if (!next) return { ...response, status: 'blocked', reasonCode: 'dispatch_agent_not_authorized' };
  const { step_id, n, agent, agent_mode, agent_mode_contract, handoff_seq, gate, mutates, alternativas } = next;
  const legacy = { step_id, n, agent, agent_mode, agent_mode_contract, handoff_seq, gate, mutates, alternativas };
  return { ...response, status: 'candidate',
    next_dispatch: !stored.lifecycleVersion && args.requested_agent === undefined ? legacy : next,
    ...candidateReceipt(stored, next) };
}

const PENDING_RESULT = '<preencher_resultado_da_etapa>';
const RESULT_MARKERS = new Set([
  PENDING_RESULT, '<id_emitido_pelo_delegado>', '<valor_exato_do_banner_do_delegado>',
  '<veredito_real_do_delegado>', '<done | failed | blocked>',
]);
function isReceiptSentinel(value) {
  return typeof value === 'string' && /^(?:n\/a|none)$/i.test(value.trim());
}

function isResultText(value) {
  return typeof value === 'string' && Boolean(value.trim())
    && !isReceiptSentinel(value) && !RESULT_MARKERS.has(value);
}

function isPlanReference(value) {
  return isResultText(value) && normalizeProjectPath(value) === value
    && /^docs\/plans\/[a-z-]+\/[A-Za-z0-9][A-Za-z0-9._-]{0,190}\.md$/.test(value);
}

const CONDITIONAL_NO_OP = new Map([
  ['testes_red', 'test_last'],
  ['testes_pos_implementacao', 'tdd_ja_coberto'],
  ['characterization_tests', 'cobertura_existente_suficiente'],
  ['adaptacao_breaking_changes', 'compilacao_sem_quebra'],
  ['testes_caracterizacao', 'cobertura_existente_suficiente'],
  ['documentacao_release', 'documentacao_atualizada'],
]);

function receiptRequirements(stored, stage, agent) {
  const contract = stage.output_contracts?.[agent];
  const materializes = contract === 'materialized_plan';
  const reviewsPlan = agent === '@plan-critic';
  const earlier = stored.pipeline.etapas.filter((item) => item.n < stage.n);
  const afterExecution = earlier.some((item) => item.mutates);
  const mode = stage.agent_modes?.[agent];
  const checksExecution = afterExecution && (
    (agent === '@code-review' && ['geral', 'adr'].includes(mode))
    || (agent === '@agent-auditor' && mode === 'default')
  );
  const testsExecution = afterExecution && agent === '@test-engineer';
  const plan = materializes || reviewsPlan || stage.mutates === true || checksExecution || testsExecution;
  const recordedPlan = earlier.findLast((item) => isPlanReference(stored.completed.get(item.step_id)?.materializedPlanRef));
  const priorPlan = recordedPlan ? stored.completed.get(recordedPlan.step_id).materializedPlanRef : undefined;
  const registeredPlan = isPlanReference(stored.structural?.plan_ref) ? stored.structural.plan_ref : undefined;
  return {
    contract, materializes, reviewsPlan, checksExecution, plan,
    planRef: !materializes && plan ? (reviewsPlan ? priorPlan || registeredPlan : registeredPlan || priorPlan) : undefined,
    artifact: materializes || stage.mutates === true,
    conditionalNoOp: stage.mutates === true && !contract && isResultText(stage.condicao)
      ? CONDITIONAL_NO_OP.get(stage.step_id) : undefined,
    graphEvidence: stage.graph_requirement,
    gate: stage.gate === 'human_explicit',
  };
}

function validConditionalNoOp(stored, stage, agent, delta, requirements) {
  if (!requirements.conditionalNoOp || delta.condition_not_applicable !== requirements.conditionalNoOp
      || !isResultText(delta.verification_command_output)
      || !Array.isArray(delta.files_modified) || delta.files_modified.length
      || !Array.isArray(delta.files_created) || delta.files_created.length) return false;

  const technical = stored.technicalDelivery;
  const testOrder = technical?.step === stage.step_id && technical.role === agent ? technical.testOrder : undefined;
  if (stage.step_id === 'testes_red' && testOrder !== 'test-last') return false;
  if (stage.step_id === 'testes_pos_implementacao') {
    return testOrder !== 'test-last' && stored.completed.get('testes_red')?.authoredRedTests === true;
  }
  return true;
}

function validReceiptFiles(value, descriptionKey) {
  return Array.isArray(value) && value.every((item) => {
    if (typeof item === 'string') return isResultText(item) && normalizeProjectPath(item) !== null;
    return isRecord(item) && isResultText(item.path) && normalizeProjectPath(item.path) !== null
      && isResultText(item[descriptionKey]);
  });
}

function buildReceiptTemplate(stored, trace, next, requirements) {
  const note = profileNote(stored.assessment);
  const { contract } = requirements;
  const graphDigest = next.delivery_digests?.[next.agent];
  const technical = stored.technicalDelivery;
  const technicalDigest = technical?.step === next.step_id && technical.role === next.agent
    ? technical.digest : undefined;
  return {
    workflow_trace_id: trace,
    step_id: next.step_id,
    n: next.n,
    handoff_seq: next.handoff_seq ?? next.n,
    agent: next.agent,
    ...(next.agent_mode_contract !== undefined
      ? { agent_mode: next.agent_mode, agent_mode_contract: next.agent_mode_contract } : {}),
    receipt_id: '<id_emitido_pelo_delegado>',
    banner_ref: '<valor_exato_do_banner_do_delegado>',
    artefato: requirements.artifact ? PENDING_RESULT : 'N/A',
    plan_ref: requirements.planRef ?? (requirements.plan ? PENDING_RESULT : 'N/A'),
    gate_resolucao: requirements.gate ? PENDING_RESULT : 'none',
    verdict_from_agent: '<veredito_real_do_delegado>',
    status: '<done | failed | blocked>',
    step_delta: {
      mode: next.mutates ? 'mutation' : 'readonly_analysis',
      files_modified: next.mutates ? PENDING_RESULT : [],
      files_created: next.mutates || contract === 'materialized_plan' ? PENDING_RESULT : [],
      plan_conformance: next.mutates || requirements.materializes ? PENDING_RESULT
        : { within_allowed_files: true, out_of_scope_files: [] },
      notes_for_next_step: `${note} <observações do delegado>`,
      ...(contract === 'materialized_plan' ? { materialized_plan_ref: PENDING_RESULT } : {}),
      ...(contract === 'business_rules_validation' ? { business_rules_validation: PENDING_RESULT } : {}),
      ...(graphDigest ? { graph_delivery_digest: graphDigest, consumed_graph_evidence_ids: PENDING_RESULT } : {}),
      ...(next.technical_context?.[next.agent] ? { technical_context_digest: technicalDigest ?? PENDING_RESULT } : {}),
    },
  };
}
function formatReceiptYamlTemplate(template, requirements) {
  const lines = ['```yaml', 'receipt:'];
  function appendMap(value, indent) {
    for (const [key, field] of Object.entries(value)) {
      if (isRecord(field)) {
        lines.push(`${indent}${key}:`);
        appendMap(field, indent + '  ');
      } else {
        lines.push(`${indent}${key}: ${JSON.stringify(field)}`);
      }
    }
  }
  appendMap(template, '  ');
  if (requirements.conditionalNoOp) {
    lines.push('# Sem alteração: informe step_delta.condition_not_applicable: ' + requirements.conditionalNoOp
      + ' com verification_command_output, listas vazias e artefato: N/A. Preserve plano e gate.');
  }
  if (requirements.graphEvidence) {
    lines.push('# Em step_delta, use graph_evidence_ref ou graph_evidence; não use os dois.');
    if (requirements.graphEvidence.modes?.length > 1 || requirements.graphEvidence.affected_projects) {
      lines.push('# Entregue as evidências em lista, na ordem canônica dos modos ou projetos.');
    }
    if (requirements.graphEvidence.level === 'optional') {
      lines.push('# Sem evidência, use graph_skip_reason somente se a contingência do kernel se aplicar.');
    }
  }
  lines.push('```');
  return lines.join('\n');
}
function hasPendingReceiptField(value) {
  if (RESULT_MARKERS.has(value)) return true;
  return (Array.isArray(value) || isRecord(value)) && Object.values(value).some(hasPendingReceiptField);
}

function readGraphEvidence(args) {
  const page = args.evidence_page;
  if (Object.keys(args).length !== 2 || !matches(token, args.trace) || !isRecord(page)
      || Object.keys(page).length !== Object.keys(evidencePageProperties).length
      || !Object.entries(evidencePageProperties).every(([key, spec]) => matches(spec, page[key]))
      || page.offset > evidencePageProperties.offset.maximum) return null;
  return graphDispatch(loadWorkflowState(args.trace), page);
}

function validateGraphReceipt(stored, expected, delta, output) {
  if (!stored.workflow) return null;
  if (!stored.pipeline) return 'graph_policy_unavailable';
  if (runtimeFingerprint() !== RUNTIME_FINGERPRINT) return 'graph_runtime_restart_required';
  if (stored.pendingScope) return 'structural_replan_required';
  const pending = stored.pipeline.etapas.find((item) => item.n === expected.n);
  if (pending?.mutates && pending.migration_batch && stored.preparedStep !== pending.step_id) {
    return 'graph_batch_preflight_required';
  }
  if (pending?.mutates && !stored.locked && stored.pipeline.etapas.some((item) =>
      item.graph_requirement?.level === 'required'
      && ['structural_delta', 'migration_validation'].includes(item.graph_requirement.mode))) {
    return 'graph_baseline_preflight_required';
  }
  const completed = Object.fromEntries(stored.completed);
  const receipts = Object.fromEntries(
    [...stored.completed].filter(([, value]) => value.claim).map(([id, value]) => [id, value.claim]),
  );
  const verdict = pythonJson(['-I', '-B', GRAPH_POLICY], {
    action: 'validate_step', pipeline: stored.pipeline, receipts, completed, previous_scope: stored.structural,
    number: expected.n, agent: expected.agent, handoff_seq: expected.handoff_seq, delta,
    ...(output ? { project_next: true, trace: stored.trace } : {}),
  }, GRAPH_RECEIPT_TIMEOUT_MS);
  if (verdict?.reasonCode !== 'allowed') return verdict?.reasonCode || 'graph_evidence_unavailable';
  if (output) output.projection = verdict.projection;
  const stage = stored.pipeline.etapas.find((item) => item.n === expected.n);
  const update = verdict.observed_scope;
  if (update) {
    if (update.project && !stored.structural?.project && !resolveProject({ id: update.project }).registered) {
      return 'structural_project_not_registered';
    }
    const check = buildPipeline(stored.workflow, stored.assessment, stored.evidence, update, stored);
    if (!check.pipeline) return check.pipeline_error || 'graph_policy_unavailable';
    if (check.replan_required) stored.pendingScope = update;
  }
  stored.completed.set(stage.step_id, {
    agent: expected.agent, handoff_seq: expected.handoff_seq, claim: verdict.claim, skip: verdict.skip,
    inconclusive: verdict.inconclusive, graph_dependencies: verdict.graph_dependencies,
    inconclusive_evidence_ids: verdict.inconclusive_evidence_ids,
    ...(stage.output_contracts?.[expected.agent] === 'materialized_plan'
      ? { materializedPlanRef: delta.materialized_plan_ref } : {}),
    ...(stage.step_id === 'testes_red' ? {
      authoredRedTests: Boolean(delta.files_modified?.length || delta.files_created?.length),
    } : {}),
  });
  return null;
}

function canonicalDigest(value) {
  function canonical(value) {
    if (Array.isArray(value)) return value.map(canonical);
    if (!isRecord(value)) return value;
    return Object.fromEntries(Object.keys(value).sort().map((key) => [key, canonical(value[key])]));
  }
  return createHash('sha256').update(JSON.stringify(canonical(value))).digest('hex');
}

function prepareLifecycleStep(args) {
  if (Object.keys(args).some((key) => !['trace', 'prepare_step', 'expected_state_revision', 'requested_agent'].includes(key))
      || !matches(token, args.trace) || !matches(stateRevisionSpec, args.expected_state_revision)
      || (args.requested_agent !== undefined && !matches(validateProperties.agent, args.requested_agent))) {
    return null;
  }
  const stored = loadWorkflowState(args.trace, true);
  if (stored?.lifecycleVersion !== LIFECYCLE_VERSION) return lifecycleFailure('lifecycle_trace_required');
  if (stored.stateRevision !== args.expected_state_revision) return lifecycleFailure('state_revision_mismatch');
  if (needsFastRecheck(stored)) return lifecycleFailure('fast_profile_recheck_required');
  if (stored.policyRevision !== runtimeFingerprint()) return lifecycleFailure('graph_revalidation_required');
  const { next_dispatch: projected, reasonCode } = graphDispatch(stored);
  if (!projected) return lifecycleFailure(reasonCode || 'no_pending_stage');
  const next = selectDispatchAgent(projected, args.requested_agent);
  if (!next) return lifecycleFailure('dispatch_agent_not_authorized');
  if ((next.mutates || next.gate === 'human_explicit') && !stored.locked) {
    return lifecycleFailure('workflow_gate_required');
  }
  const materializes = next.effect_class === 'plan_materialization'
    || (next.effect_class === undefined && next.output_contracts?.[next.agent] === 'materialized_plan');
  if (materializes && (next.output_contracts?.[next.agent] !== 'materialized_plan'
      || next.output_scope?.trace !== stored.trace || next.output_scope?.workflow !== stored.workflow
      || !next.output_scope?.plan_types?.length)) {
    return lifecycleFailure('plan_materialization_scope_required');
  }
  if (!materializes && !next.mutates && hasPossibleStageEffect(next)) {
    // A new effect class cannot acquire authority through an old read-only dispatch.
    return lifecycleFailure('host_effect_authority_required');
  }
  if (stored.attempt) {
    // An observation cannot grant another caller the right to dispatch an active attempt.
    return lifecycleFailure('step_attempt_active');
  }
  const freshnessFailure = validatePreparationDependencies(stored, next);
  if (freshnessFailure) return lifecycleFailure(freshnessFailure);
  reserveLifecycleStep(stored, next);
  const failure = persistWorkflowState(stored, { stateRevision: args.expected_state_revision });
  if (failure) return lifecycleFailure(failure);
  return { trace: args.trace, status: 'prepared', can_invoke: false, ...preparedDispatch(stored, next) };
}

function validatePreparationDependencies(stored, next) {
  if (!hasPossibleStageEffect(next) && !next.structural_context.evidence?.length) return null;
  const result = pythonJson(['-I', '-B', GRAPH_POLICY], {
    action: 'preflight_step', pipeline: stored.pipeline, completed: Object.fromEntries(stored.completed),
    receipts: Object.fromEntries([...stored.completed].filter(([, entry]) => entry.claim)
      .map(([id, entry]) => [id, entry.claim])),
    number: next.n, agent: next.agent,
  }, GRAPH_PREFLIGHT_TIMEOUT_MS);
  return result?.reasonCode === 'allowed' ? null : result?.reasonCode || 'graph_evidence_unavailable';
}

function pendingPipelineStage(stored, stages = stored.pipeline?.etapas) {
  if (!Array.isArray(stages)) return undefined;
  const last = stages.findLast((item) => stored.completed.has(item.step_id))?.n || 0;
  return stages.find((item) => item.n > last && !stored.completed.has(item.step_id));
}

function needsFastRecheck(stored) {
  if (stored.assessment.execution_profile !== 'FAST') return false;
  const pending = pendingPipelineStage(stored);
  return (stored.evidence?.mutates === true && !stored.fastProfileRechecked)
    || Boolean(pending && hasPossibleStageEffect(pending));
}

function hasPossibleStageEffect(stage) {
  if (stage.effect_class === undefined) {
    return stage.mutates === true || Object.values(stage.output_contracts ?? {}).includes('materialized_plan');
  }
  return stage.effect_class !== 'read_only' && stage.effect_class !== 'verification';
}

function canAutoPrepare(stored, next) {
  return Boolean(next && !next.alternativas.length && !needsFastRecheck(stored) && !hasPossibleStageEffect(next) && next.gate === 'none' && !next.technical_context
    && !next.structural_context.evidence?.length && !stored.pendingScope && !stored.replanRequired);
}

function reserveLifecycleStep(stored, next) {
  const dispatchId = canonicalDigest(next);
  stored.finishedAt = undefined;
  stored.attempt = { id: randomUUID(), step: next.step_id, number: next.n,
    dispatchId, agent: next.agent, agentMode: next.agent_mode, pipelineRevision: stored.pipelineRevision,
    status: 'prepared', mutates: next.mutates, effect_class: next.effect_class,
    issuedRevision: stored.stateRevision === undefined ? 1 : stored.stateRevision + 1 };
}

function attemptSnapshot(stored) {
  const attempt = stored.attempt;
  return attempt ? { step_attempt_id: attempt.id, step_id: attempt.step,
    status: attempt.status || 'prepared', ...(attempt.suspension ? { reasonCode: attempt.suspension.reasonCode } : {}) } : null;
}

function historicalResult(result) {
  const { next_dispatch, receipt_template, receipt_yaml, dispatch_id, step_attempt_id, ...history } = result;
  return history;
}

function historicalReplay(stored, prior) {
  return {
    ...historicalResult(prior.result), completion_state_revision: prior.stateRevision, ...lifecycleFields(stored),
    canAdvance: false, replayed: true, attempt_state: attemptSnapshot(stored),
    advance_status: stored.attempt ? 'reconciliation_required'
      : stored.replanRequired ? 'replan_required' : 'revalidation_required',
  };
}

function reconcileLifecycleStep(args) {
  const { trace, step_attempt_id: id, expected_state_revision: revision,
    reconcile_step: disposition, confirmation_ref: confirmation } = args;
  if (Object.keys(args).some((key) => !['trace', 'step_attempt_id', 'expected_state_revision',
    'reconcile_step', 'confirmation_ref'].includes(key))
      || !matches(token, trace) || !matches(token, id) || !matches(stateRevisionSpec, revision)
      || !['suspend', 'confirmed_not_run'].includes(disposition)
      || (disposition === 'confirmed_not_run' ? !matches(token, confirmation) : confirmation !== undefined)) return null;
  const stored = loadWorkflowState(trace, true);
  if (stored?.lifecycleVersion !== LIFECYCLE_VERSION) return lifecycleFailure('lifecycle_trace_required');
  if (stored.stateRevision !== revision) return lifecycleFailure('state_revision_mismatch');
  const attempt = stored.attempt;
  if (!attempt || attempt.id !== id) return lifecycleFailure('step_attempt_mismatch');
  if (disposition === 'confirmed_not_run' && attempt.status !== 'suspended') {
    return lifecycleFailure('step_suspension_required');
  }
  // A reference records the host/operator's determination. It is not evidence that a tool ran.
  if (disposition === 'confirmed_not_run') {
    stored.history[id] = { ...attempt.suspension, step: attempt.step, agent: attempt.suspension?.agent,
      reconciliation: { disposition, confirmation }, reconciliationRevision: revision + 1 };
    stored.attempt = undefined;
    stored.technicalDelivery = undefined;
  } else if (attempt.status !== 'suspended') {
    attempt.status = 'suspended';
    attempt.suspension = { reasonCode: 'step_outcome_unknown', stateRevision: revision + 1 };
  } else {
    return { ...lifecycleFields(stored), canAdvance: false, attempt_state: attemptSnapshot(stored),
      status: 'reconciliation_required', reasonCode: attempt.suspension.reasonCode };
  }
  const failure = persistWorkflowState(stored, { stateRevision: revision });
  if (failure) return lifecycleFailure(failure);
  return { ...lifecycleFields(stored), canAdvance: false, attempt_state: attemptSnapshot(stored),
    status: stored.attempt ? 'reconciliation_required' : 'reconciled',
    reasonCode: stored.attempt?.suspension.reasonCode || 'step_not_run_confirmed' };
}

function completeLifecycleStep(args) {
  const { expected_state_revision: revision, step_attempt_id: id, ...receiptArgs } = args;
  if (!validArguments(receiptArgs) || !matches(stateRevisionSpec, revision)
      || !matches(token, id)) return null;
  const stored = loadWorkflowState(args.trace, true);
  if (stored?.lifecycleVersion !== LIFECYCLE_VERSION) return lifecycleFailure('lifecycle_trace_required');
  const prior = Object.hasOwn(stored.history, id) ? stored.history[id] : undefined;
  let digests;
  try { digests = receiptDigests(receiptArgs.text); } catch {
    return lifecycleFailure('receipt_invalid');
  }
  if (!digests) return lifecycleFailure('receipt_invalid');
  if (prior) {
    if (prior.reconciliation) return lifecycleFailure('step_attempt_reconciled');
    if (!matchesReceiptDigest(digests, prior.receiptDigest, prior.semanticReceiptDigest)
        || prior.agent !== args.agent || prior.number !== args.n || prior.handoffSeq !== args.handoff_seq) {
      return lifecycleFailure('receipt_replay_conflict');
    }
    return historicalReplay(stored, prior);
  }
  const suspension = stored.attempt?.suspension;
  if (stored.attempt?.id === id && suspension
      && matchesReceiptDigest(digests, suspension.receiptDigest, suspension.semanticReceiptDigest)
      && suspension.agent === args.agent && suspension.number === args.n
      && suspension.handoffSeq === args.handoff_seq) {
    return historicalReplay(stored, suspension);
  }
  const hydrationOnly = stored.attempt?.id === id && stored.attempt.status !== 'suspended'
    && stored.attempt.hydratedThrough === stored.stateRevision
    && revision >= stored.attempt.issuedRevision && revision < stored.stateRevision;
  if (stored.stateRevision !== revision && !hydrationOnly) return lifecycleFailure('state_revision_mismatch');
  const currentRevision = stored.stateRevision;
  if (stored.policyRevision !== runtimeFingerprint()) return lifecycleFailure('graph_revalidation_required');
  if (!stored.attempt || stored.attempt.id !== id || stored.attempt.number !== args.n
      || stored.attempt.pipelineRevision !== stored.pipelineRevision) {
    return lifecycleFailure('step_attempt_mismatch');
  }
  const { next_dispatch: projected, reasonCode } = graphDispatch(stored);
  const live = selectDispatchAgent(projected, stored.attempt.agent);
  if (live && (live.agent !== args.agent || (stored.attempt.agentMode !== undefined
      && live.agent_mode !== stored.attempt.agentMode))) return lifecycleFailure('receipt_dispatch_mismatch');
  if (!live || canonicalDigest(live) !== stored.attempt.dispatchId) {
    return lifecycleFailure(reasonCode || 'dispatch_revalidation_required');
  }
  const verdict = checkStepReceipt(receiptArgs, stored, digests);
  const next = verdict.next_dispatch;
  const result = historicalResult(verdict);
  const drift = result.reasonCode === 'plan_drift_detected';
  if (!result.canAdvance && !drift && result.reasonCode !== 'receipt_not_done') return result;

  const updatedRevision = currentRevision + 1;
  const record = { receiptDigest: digests.raw, step: stored.attempt.step, agent: args.agent, number: args.n,
    ...(digests.semantic !== undefined ? { semanticReceiptDigest: digests.semantic } : {}),
    ...(live.effect_class ? { effect_class: live.effect_class } : {}),
    handoffSeq: args.handoff_seq, result, stateRevision: updatedRevision,
    ...(stored.technicalDelivery ? { technicalEvidence: {
      phases: stored.technicalDelivery.phases, superseded: stored.technicalDelivery.history,
    } } : {}) };
  if (!result.canAdvance && !drift && (hasPossibleStageEffect(live) || result.tracking_status === 'blocked')) {
    stored.attempt.status = 'suspended';
    stored.attempt.suspension = { ...record, reasonCode: 'step_outcome_unknown' };
    const failure = persistWorkflowState(stored, { stateRevision: currentRevision });
    if (failure) return lifecycleFailure(failure);
    return { ...result, ...lifecycleFields(stored), attempt_state: attemptSnapshot(stored),
      advance_status: 'reconciliation_required' };
  }
  stored.history[id] = record;
  stored.attempt = undefined;
  stored.technicalDelivery = undefined;
  if (drift) {
    stored.replanRequired = true;
    stored.fastProfileRechecked = false;
    stored.riskLocked = Boolean(stored.riskLocked || stored.locked);
    stored.locked = false;
    stored.preparedStep = undefined;
  }
  stored.finishedAt = result.canAdvance && stored.pipeline.etapas.every((step) => stored.completed.has(step.step_id))
    ? Date.now() : undefined;
  const canPrepare = result.canAdvance && canAutoPrepare(stored, next);
  if (canPrepare) reserveLifecycleStep(stored, next);
  const failure = persistWorkflowState(stored, { stateRevision: currentRevision });
  if (failure) return lifecycleFailure(failure);
  return {
    ...result, ...lifecycleFields(stored), completion_state_revision: updatedRevision,
    ...(drift ? { replan_required: true, advance_status: 'replan_required' } : {}),
    ...(canPrepare ? preparedDispatch(stored, next) : next ? {
      next_dispatch: next, ...candidateReceipt(stored, next), advance_status: 'candidate',
    } : {}),
  };
}

function receiptDigests(text, receipt = extractReceiptFromText(text)) {
  if (!isRecord(receipt)) return null;
  const raw = canonicalDigest(receipt);
  // Canonicalize only the prose covered by the replay contract. Identity,
  // authority and artifact fields retain their original interpretation.
  const unicodeEscape = /\\u[0-9a-fA-F]{4}/;
  if (typeof receipt.verdict_from_agent !== 'string' || !unicodeEscape.test(receipt.verdict_from_agent)) {
    return { raw };
  }
  const { verdict_from_agent } = extractReceiptFromText(text, { decodeUnicode: true });
  const semantic = canonicalDigest({ ...receipt, verdict_from_agent });
  // An unmarked historical digest cannot distinguish a literal escape from
  // an escaped character under the old parser. Require its original form.
  return { raw, semantic, legacyAlias: unicodeEscape.test(verdict_from_agent) ? undefined : semantic };
}

function matchesReceiptDigest(digests, raw, semantic) {
  return semantic === undefined
    ? raw === digests.raw || raw === digests.legacyAlias
    : semantic === (digests.semantic ?? digests.raw);
}

function checkNegativeReceipt(receipt, notes, note, stored, stage) {
  const motivo = notes.slice(note.length).trim().split('\n')[0].trim();
  const legacyCode = MOTIVOS_BLOCKED.find((code) => motivo === code
    || (motivo.startsWith(code) && /^[:\s(]/.test(motivo.slice(code.length))));
  if (!Object.hasOwn(receipt, 'block_reason_code') && !Object.hasOwn(receipt, 'block_reason_detail')) {
    if (!motivo || (receipt.status === 'blocked' && !legacyCode)) {
      return { invalid_fields: ['motivo'], motivos_blocked: MOTIVOS_BLOCKED };
    }
    return { motivo };
  }
  const { block_reason_code: code, block_reason_detail: detail } = receipt;
  const requirements = receiptRequirements(stored, stage, receipt.agent);
  const technical = Boolean(stage.technical_context?.[receipt.agent]);
  const graph = Boolean(stage.graph_requirement);
  const applicable = {
    artefato_nao_gravado: requirements.artifact,
    aguarda_confirmacao: requirements.plan || requirements.gate,
    alvo_divergente: true,
    pre_condicao_plano: requirements.plan,
    plan_drift_detected: stage.mutates === true || requirements.checksExecution,
    PREFLIGHT_REQUIRED: requirements.reviewsPlan || graph || requirements.gate,
    conformidade_reprovada_retorno_execucao: requirements.checksExecution,
    technical_context_unavailable: technical,
    graph_evidence_inconclusive: graph,
  };
  const declaredLegacy = Object.keys(applicable).find((key) => motivo === key
    || (motivo.startsWith(key) && /^[:\s(]/.test(motivo.slice(key.length))));
  if (!Object.hasOwn(applicable, code) || !applicable[code] || (declaredLegacy && declaredLegacy !== code)) {
    return { invalid_fields: ['block_reason_code'] };
  }
  // A declaration cannot replace the kernel's verified transition code.
  return { motivo: detail.trim(), block_reason_code: code, block_reason_source: 'delegate_declared' };
}

function checkStepReceipt({ text, ...expected }, lifecycleState, receiptHashes) {
  const fail = (reasonCode, extra = {}) => ({
    canAdvance: false, tracking_status: 'failed', reasonCode, ...extra,
  });
  let receipt;
  try { receipt = extractReceiptFromText(text); } catch {
    return fail('receipt_invalid', {
      hint: 'Envie exatamente um bloco YAML cercado (```yaml) com mapa raiz `receipt:` sem chaves duplicadas.',
    });
  }
  if (!isRecord(receipt)) {
    return fail('receipt_required', {
      hint: 'Esperado um bloco YAML cercado (```yaml) com mapa raiz `receipt:` e `step_delta.notes_for_next_step` (JSON puro não é aceito).',
    });
  }
  const invalid = RECEIPT_FIELDS.filter((key) => (key === 'n' || key === 'handoff_seq'
    ? !Number.isSafeInteger(receipt[key])
    : typeof receipt[key] !== 'string' || !receipt[key].trim()));
  if (!invalid.includes('status') && !['done', 'failed', 'blocked'].includes(receipt.status)) {
    invalid.push('status');
  }
  invalid.push(...structuredBlockReasonErrors(receipt));
  if (invalid.length) return fail('receipt_invalid', { invalid_fields: invalid });
  if (!['n', 'agent', 'handoff_seq'].every((key) => receipt[key] === expected[key])) {
    return fail('receipt_dispatch_mismatch');
  }
  const stored = lifecycleState || loadWorkflowState(expected.trace);
  if (!stored) return fail('profile_not_assessed');
  if (stored.lifecycleVersion && !lifecycleState) return fail('step_attempt_required');
  if (stored.projectBinding && !currentProjectBinding(stored.projectBinding)) return fail('project_binding_changed');
  if (!stored.workflow || !Array.isArray(stored.pipeline?.etapas)) {
    return fail(stored.pipelineError || 'workflow_pipeline_required');
  }
  const stage = stored.pipeline.etapas.find((item) => item.n === expected.n);
  if (!stage || ![stage.agent, ...(stage.alternativas || [])].includes(expected.agent)
      || (stage.agent_mode_contract === undefined
        && ((receipt.workflow_trace_id !== undefined && receipt.workflow_trace_id !== expected.trace)
          || (receipt.step_id !== undefined && receipt.step_id !== stage.step_id)))) {
    return fail('receipt_dispatch_mismatch');
  }
  if (!matchesCapabilityReceipt(receipt, stage, expected.trace)) {
    return fail('receipt_mode_mismatch', stage?.agent_mode_contract === undefined ? {} : {
      expected_receipt_fields: {
        workflow_trace_id: expected.trace, step_id: stage.step_id,
        agent_mode: stage.agent_modes?.[receipt.agent] ?? stage.agent_mode,
        agent_mode_contract: stage.agent_mode_contract,
      },
    });
  }
  const strict = stage?.agent_mode_contract !== undefined;
  const digests = strict ? (receiptHashes || receiptDigests(text, receipt)) : null;
  if (strict) {
    const prior = stored.completed.get(stage.step_id);
    if (prior) {
      if (!matchesReceiptDigest(digests, prior.receipt_digest, prior.semantic_receipt_digest)) {
        return fail('receipt_replay_conflict');
      }
      const projected = graphDispatch(stored);
      return { canAdvance: true, tracking_status: 'done', reasonCode: 'allowed', replayed: true,
        ...(projected.next_dispatch ? { next_dispatch: projected.next_dispatch } : {}),
        ...(projected.reasonCode ? { graph_context_error: projected.reasonCode } : {}),
        ...(stored.pendingScope ? { replan_required: true } : {}) };
    }
    const next = stored.pipeline.etapas.find((item) => !stored.completed.has(item.step_id));
    if (expected.handoff_seq !== stage.n) return fail('receipt_dispatch_mismatch');
    if (next?.step_id !== stage.step_id) {
      const missingGraph = stored.pipeline.etapas.some((preceding) =>
        preceding.n < stage.n && preceding.graph_requirement?.level === 'required'
        && !stored.completed.has(preceding.step_id));
      return fail(missingGraph ? 'graph_prerequisite_missing' : 'receipt_dispatch_mismatch');
    }
  }
  const note = profileNote(stored.assessment);
  if (receipt.status === 'done' && !isRecord(receipt.step_delta)) {
    return fail('receipt_invalid', { invalid_fields: ['step_delta'] });
  }
  const delta = isRecord(receipt.step_delta) ? receipt.step_delta : {};
  const notes = delta.notes_for_next_step;
  if (typeof notes !== 'string' || !(notes === note || notes.startsWith(`${note}\n`)
      || notes.startsWith(`${note} `))) {
    return fail('receipt_profile_mismatch', {
      expected_notes_prefix: note,
      hint: 'receipt.step_delta.notes_for_next_step deve iniciar com o prefixo, seguido de espaço ASCII ou quebra de linha.',
    });
  }
  if (receipt.status !== 'done') {
    const result = checkNegativeReceipt(receipt, notes, note, stored, stage);
    if (result.invalid_fields) return fail('receipt_invalid', result);
    return { canAdvance: false, tracking_status: receipt.status, reasonCode: 'receipt_not_done', ...result };
  }
  const requirements = receiptRequirements(stored, stage, expected.agent);
  const claimsNoOp = Object.hasOwn(delta, 'condition_not_applicable');
  const noOp = claimsNoOp && validConditionalNoOp(stored, stage, expected.agent, delta, requirements);
  const invalidResults = [...RECEIPT_FIELDS, 'step_delta'].filter((key) => hasPendingReceiptField(receipt[key]));
  for (const [key, description] of [['files_modified', 'summary'], ['files_created', 'purpose']]) {
    const required = stage.mutates || (requirements.materializes && key === 'files_created');
    if ((required || Object.hasOwn(delta, key)) && !validReceiptFiles(delta[key], description)) {
      invalidResults.push('step_delta.' + key);
    }
  }
  if (claimsNoOp && (!noOp || receipt.artefato.trim().toLowerCase() !== 'n/a')) {
    invalidResults.push('step_delta.condition_not_applicable');
  }
  if (requirements.graphEvidence && delta.graph_skip_reason && (delta.graph_evidence_ref || delta.graph_evidence)) {
    return fail('graph_evidence_invalid');
  }
  if (notes === note + ' <observações do delegado>') invalidResults.push('step_delta.notes_for_next_step');
  for (const [key, required] of [['receipt_id', true], ['banner_ref', true], ['verdict_from_agent', true],
    ['artefato', requirements.artifact && !noOp], ['plan_ref', requirements.plan], ['gate_resolucao', requirements.gate]]) {
    if (required && !isResultText(receipt[key])) invalidResults.push(key);
  }
  for (const [key, sentinel] of [['artefato', 'n/a'], ['plan_ref', 'n/a'], ['gate_resolucao', 'none']]) {
    if (isReceiptSentinel(receipt[key]) && receipt[key].trim().toLowerCase() !== sentinel) invalidResults.push(key);
  }
  if (requirements.plan && (!isPlanReference(receipt.plan_ref)
      || (requirements.planRef && receipt.plan_ref !== requirements.planRef))) invalidResults.push('plan_ref');
  if (requirements.artifact && !noOp && normalizeProjectPath(receipt.artefato) === null) invalidResults.push('artefato');
  if (requirements.materializes && (!isPlanReference(delta.materialized_plan_ref)
      || delta.materialized_plan_ref !== receipt.plan_ref || receipt.artefato !== delta.materialized_plan_ref)) {
    invalidResults.push('step_delta.materialized_plan_ref');
  }
  if (requirements.contract === 'business_rules_validation' && !isRecord(delta.business_rules_validation)) {
    invalidResults.push('step_delta.business_rules_validation');
  }
  if (invalidResults.length) return fail('receipt_invalid', { invalid_fields: [...new Set(invalidResults)] });
  const rule = stage?.technical_context?.[expected.agent];
  const technical = stored.technicalDelivery;
  if (stored.lifecycleVersion && technical) {
    const bound = loadProjects()?.find((entry) => entry.id === technical.project);
    if (technical.attemptId !== stored.attempt?.id || !bound?.path_externo
        || !Object.values(technical.manifests || {}).every((manifest) => technicalManifestCurrent(manifest, bound.path_externo))) {
      return fail('technical_dependencies_changed');
    }
  }
  const matchesStage = technical?.step === stage?.step_id && technical?.role === expected.agent;
  if (rule) {
    if (!matchesStage || technical.mode !== rule.mode || technical.project !== rule.project) {
      return fail('technical_delivery_required');
    }
    if (typeof delta.technical_context_digest !== 'string' || technical.digest !== delta.technical_context_digest) {
      return fail('technical_delivery_mismatch');
    }
    if (rule.phases.some((phase) => !technical.phases[phase])) {
      return fail('technical_phase_required');
    }
  } else if (delta.technical_context_digest !== undefined
    && (!matchesStage || technical.digest !== delta.technical_context_digest)) {
    return fail('technical_delivery_unobserved');
  }
  const modeReason = receiptDispatchModeReason(delta.mode, stage ? stage.mutates === true : undefined);
  if (modeReason !== 'allowed') {
    return fail(modeReason, {
      invalid_fields: ['step_delta.mode'],
      expected_step_delta_mode: stage?.mutates === true ? 'mutation' : 'readonly_analysis',
    });
  }
  const conformance = receiptPlanConformanceReason(delta.plan_conformance);
  if (conformance === 'receipt_invalid') {
    return fail(conformance, { invalid_fields: ['step_delta.plan_conformance'] });
  }
  if (conformance === 'plan_drift_detected') {
    return { canAdvance: false, tracking_status: 'blocked', reasonCode: conformance,
      motivo: conformance };
  }
  const graphOutput = lifecycleState ? {} : undefined;
  const graphError = validateGraphReceipt(stored, expected, delta, graphOutput);
  if (graphError) return fail(graphError);
  if (strict) {
    const completed = stored.completed.get(stage.step_id);
    if (!completed) return fail('graph_policy_unavailable');
    completed.receipt_digest = digests.raw;
    if (digests.semantic !== undefined) completed.semantic_receipt_digest = digests.semantic;
    completed.agent_mode = receipt.agent_mode;
    if (matchesStage && technical.digest) completed.technical_context_digest = technical.digest;
  }
  const projected = stored.workflow ? graphDispatch(stored, undefined, graphOutput?.projection) : {};
  return { canAdvance: true, tracking_status: 'done', reasonCode: 'allowed',
     ...(noOp ? { condition_evidence_source: 'delegate_declared' } : {}),
    ...(strict ? { reported_agent_mode: receipt.agent_mode, agent_mode_contract: stage.agent_mode_contract,
      mode_provenance: 'contract_validated' } : {}),
    ...(projected.next_dispatch ? { next_dispatch: projected.next_dispatch,
      ...candidateReceipt(stored, projected.next_dispatch) } : {}),
    ...(projected.reasonCode ? { graph_context_error: projected.reasonCode } : {}),
    ...(stored.pendingScope ? { replan_required: true } : {}),
    ...(stored.completed.get(stored.pipeline?.etapas?.[expected.n - 1]?.step_id)?.inconclusive
      ? { structural_evidence: 'inconclusive' } : {}) };
}

function dispatch(request) {
  const { method, params, id } = request ?? {};
  const respond = (fields) => ({ jsonrpc: '2.0', id: id ?? null, ...fields });
  const error = (code, message) => respond({ error: { code, message } });
  const content = (value) => respond({
    result: { content: [{ type: 'text', text: JSON.stringify(value) }] },
  });
  if (request?.jsonrpc !== '2.0' || typeof method !== 'string') {
    return error(-32600, 'Requisição inválida.');
  }
  if (!Object.hasOwn(request, 'id')) return null;
  switch (method) {
    case 'initialize':
      return respond({ result: {
        protocolVersion: VERSIONS.has(params?.protocolVersion) ? params.protocolVersion : '2025-11-25',
        capabilities: { tools: {} },
        serverInfo: { name: 'governance-receipt', version: '2.6.0', runtimeFingerprint: RUNTIME_FINGERPRINT },
      } });
    case 'ping':
      return respond({ result: {} });
    case 'tools/list':
      return respond({ result: { tools: TOOLS } });
    case 'tools/call': {
      const args = params?.arguments;
      if (params?.name === ASSESS && validAssessArguments(args)) return content(assess(args));
      if (params?.name === RESOLVE && validResolveArguments(args)) return content(resolveProject(args, true));
      if (params?.name === STEP && isRecord(args) && Object.hasOwn(args, 'dispatch_query')) {
        const projection = readDispatchProjection(args);
        return projection ? content(projection) : error(-32602, 'Invalid dispatch query arguments.');
      }
      if (params?.name === STEP && isRecord(args) && Object.hasOwn(args, 'evidence_page')) {
        const page = readGraphEvidence(args);
        return page ? content(page) : error(-32602, 'Invalid graph evidence page arguments.');
      }
      if (params?.name === STEP && args?.prepare_step === true) {
        const prepared = prepareLifecycleStep(args);
        return prepared ? content(prepared) : error(-32602, 'Invalid step preparation arguments.');
      }
      if (params?.name === STEP && isRecord(args) && Object.hasOwn(args, 'reconcile_step')) {
        const result = reconcileLifecycleStep(args);
        if (!result) return error(-32602, 'Invalid lifecycle reconciliation arguments.');
        audit({ ts: new Date().toISOString(), tool: STEP, trace: args.trace,
          step_attempt_id: args.step_attempt_id, disposition: args.reconcile_step,
          reasonCode: result.reasonCode, state_revision: result.state_revision });
        return content(result);
      }
      if (params?.name === STEP && isRecord(args) && Object.hasOwn(args, 'step_attempt_id')) {
        const verdict = completeLifecycleStep(args);
        if (!verdict) return error(-32602, 'Invalid lifecycle receipt arguments.');
        audit({ ts: new Date().toISOString(), tool: STEP, trace: args.trace,
          step_attempt_id: args.step_attempt_id, reasonCode: verdict.reasonCode,
          tracking_status: verdict.tracking_status, state_revision: verdict.state_revision });
        return content(verdict);
      }
      if (params?.name === STEP && validArguments(args)) {
        const { text, ...expected } = args;
        const verdict = checkStepReceipt(args);
        // Só identidade do despacho e veredito; o texto do recibo nunca é gravado.
        const { next_dispatch, receipt_template, receipt_yaml, ...diagnostics } = verdict;
        audit({ ts: new Date().toISOString(), tool: STEP, ...expected, ...diagnostics });
        return content(verdict);
      }
      if (params?.name !== VALIDATE || !validArguments(args)) {
        return error(-32602, 'Ferramenta ou argumentos inválidos.');
      }
      const { text, ...expected } = args;
      const stored = loadWorkflowState(expected.trace);
      // Neste modo não há caminhos válidos para ler: plano e listas de efeitos são vedados.
      const verdict = stored?.workflow
        ? { canAdvance: false, reasonCode: 'workflow_step_receipt_required' } : validateDispatchReceipt({
        expected, eventTrace: expected.trace, text, gitChangedFiles: [], advisoryOnly: true,
        profileNote: stored ? profileNote(stored.assessment) : null,
      });
      // Só identidade do despacho e veredito; o texto do recibo nunca é gravado.
      audit({ ts: new Date().toISOString(), tool: VALIDATE, ...expected, ...verdict });
      return content(verdict);
    }
    default:
      return error(-32601, 'Método não encontrado.');
  }
}

readline.createInterface({ input: process.stdin, crlfDelay: Infinity }).on('line', (line) => {
  let reply;
  try {
    requestMemo = {};
    const request = JSON.parse(line);
    try { reply = dispatch(request); } catch {
      reply = { jsonrpc: '2.0', id: request?.id ?? null, error: {
        code: -32603, message: 'Estado ou política de execução indisponível.',
      } };
    }
  } catch (error) {
    reply = { jsonrpc: '2.0', id: null, error: {
      code: error instanceof SyntaxError ? -32700 : -32603,
      message: 'Não foi possível processar a requisição.',
    } };
  } finally {
    requestMemo = undefined;
  }
  if (reply) process.stdout.write(`${JSON.stringify(reply)}\n`);
});
