#!/usr/bin/env node
/**
 * Stop-Hook Mecânico de Validação de `receipt` + `step_delta`, `allowed_files`, Micro-Tarefas e Audit Log JSONL (P1/P2/P4 — R-064 / R-068).
 * Fonte de verdade do contrato: .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
 */

const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { execFileSync } = require('node:child_process');

const REQUIRED_RECEIPT_FIELDS = [
  'receipt_id',
  'n',
  'agent',
  'banner_ref',
  'handoff_seq',
  'artefato',
  'plan_ref',
  'gate_resolucao',
  'verdict_from_agent',
  'status',
];

const VALID_STATUS = new Set(['done', 'failed', 'blocked']);
const VALID_MODES = new Set(['mutation', 'readonly_analysis']);
const VALID_PLAN_EXEC_STATUS = new Set(['APPROVED', 'IN_PROGRESS']);
const MAX_INLINE_ITEMS = 10;
const HARNESS_IGNORED_PREFIXES = ['.context/', '.worktrees/'];
const BASELINE_REL_PATH = '.context/.subagent-baseline.json';
const AUDIT_DIR_REL_PATH = '.context/audit';

function normalizeRelPath(p) {
  return String(p || '')
      .trim()
      .replace(/\\/g, '/')
      .replace(/^\.\//, '');
}

function sanitizeTraceId(rawId) {
  const cleaned = String(rawId || '')
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9._-]+/g, '-')
      .replace(/^-+|-+$/g, '');
  return cleaned || 'default-session';
}

function stripInlineComment(line) {
  let quote = null;
  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i];
    if ((ch === '"' || ch === "'") && line[i - 1] !== '\\') {
      quote = quote === ch ? null : quote || ch;
    } else if (!quote && ch === '#' && (i === 0 || /\s/.test(line[i - 1]))) {
      return line.slice(0, i);
    }
  }
  return line;
}

function parseSimpleYaml(yamlText, { rejectDuplicateKeys = false, decodeUnicode = false } = {}) {
  const lines = yamlText.replace(/\r\n/g, '\n').split('\n');
  const root = Object.create(null);
  const stack = [{ indent: -1, container: root, key: null }];

  function setField(obj, key, value) {
    if (rejectDuplicateKeys && Object.hasOwn(obj, key)) {
      throw new SyntaxError('Chave duplicada no recibo YAML.');
    }
    obj[key] = value;
  }

  function splitTopLevelCsv(str) {
    const items = [];
    let current = '';
    let depth = 0;
    let quote = null;

    for (let i = 0; i < str.length; i += 1) {
      const ch = str[i];
      if (quote) {
        current += ch;
        if (ch === quote && str[i - 1] !== '\\') quote = null;
        continue;
      }
      if (ch === '"' || ch === "'") {
        quote = ch;
        current += ch;
      } else if (ch === '{' || ch === '[') {
        depth += 1;
        current += ch;
      } else if (ch === '}' || ch === ']') {
        depth = Math.max(0, depth - 1);
        current += ch;
      } else if (ch === ',' && depth === 0) {
        if (current.trim()) items.push(current.trim());
        current = '';
      } else {
        current += ch;
      }
    }
    if (current.trim()) items.push(current.trim());
    return items;
  }

  function parseScalar(raw) {
    const trimmed = raw.trim();
    if (trimmed.startsWith('{') && trimmed.endsWith('}')) {
      const obj = Object.create(null);
      const pairs = splitTopLevelCsv(trimmed.slice(1, -1));
      for (const pair of pairs) {
        const sep = pair.indexOf(':');
        if (sep !== -1) {
          const k = pair.slice(0, sep).trim().replace(/^["']|["']$/g, '');
          const v = pair.slice(sep + 1).trim();
          setField(obj, k, parseScalar(v));
        }
      }
      return obj;
    }
    if (trimmed === '' || trimmed === 'null' || trimmed === '~') return null;
    if (trimmed === 'true') return true;
    if (trimmed === 'false') return false;
    if (trimmed === '[]') return [];
    if (trimmed === '{}') return {};
    if (/^-?\d+$/.test(trimmed)) return Number.parseInt(trimmed, 10);
    if (
        (trimmed.startsWith('"') && trimmed.endsWith('"')) ||
        (trimmed.startsWith("'") && trimmed.endsWith("'"))
    ) {
      const value = trimmed.slice(1, -1);
      if (!decodeUnicode || trimmed[0] !== '"') return value;
      return value.replace(/(\\+)u([a-fA-F0-9]{4})/g, (_, slashes, hex) => {
        const tail = slashes.length % 2 ? String.fromCharCode(Number.parseInt(hex, 16)) : 'u' + hex;
        return '\\'.repeat(Math.floor(slashes.length / 2)) + tail;
      });
    }
    if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
      const inner = trimmed.slice(1, -1).trim();
      if (!inner) return [];
      return splitTopLevelCsv(inner).map((item) => parseScalar(item));
    }
    return trimmed;
  }

  for (let i = 0; i < lines.length; i += 1) {
    const rawLine = lines[i];
    const withoutComment = stripInlineComment(rawLine);
    if (!withoutComment.trim() || withoutComment.trim().startsWith('#')) continue;

    const indent = withoutComment.match(/^ */)[0].length;
    const content = withoutComment.trim();

    while (stack.length > 1 && indent <= stack[stack.length - 1].indent) {
      stack.pop();
    }
    const parent = stack[stack.length - 1];

    if (content.startsWith('- ')) {
      const itemText = content.slice(2).trim();
      if (!Array.isArray(parent.container)) {
        const grandParent = stack[stack.length - 2];
        if (grandParent && parent.key) {
          const arr = [];
          grandParent.container[parent.key] = arr;
          parent.container = arr;
        }
      }
      const colonIdx = itemText.indexOf(':');
      if (colonIdx > 0 && !itemText.startsWith('"') && !itemText.startsWith("'")) {
        const k = itemText.slice(0, colonIdx).trim();
        const vRaw = itemText.slice(colonIdx + 1).trim();
        const obj = Object.create(null);
        obj[k] = vRaw === '' ? {} : parseScalar(vRaw);
        parent.container.push(obj);
        stack.push({ indent, container: obj, key: k });
      } else {
        parent.container.push(parseScalar(itemText));
      }
      continue;
    }

    const colonIdx = content.indexOf(':');
    if (colonIdx > 0) {
      const key = content.slice(0, colonIdx).trim().replace(/^["']|["']$/g, '');
      const valRaw = content.slice(colonIdx + 1).trim();

      if (/^[|>][+-]?$/.test(valRaw)) {
        const blockLines = [];
        while (i + 1 < lines.length) {
          const nextLine = lines[i + 1];
          if (!nextLine.trim()) {
            blockLines.push('');
            i += 1;
            continue;
          }
          const nextIndent = nextLine.match(/^ */)[0].length;
          if (nextIndent <= indent) break;
          blockLines.push(nextLine.slice(indent + 2));
          i += 1;
        }
        setField(parent.container, key, blockLines.join(valRaw.startsWith('>') ? ' ' : '\n').trim());
        continue;
      }

      if (valRaw === '') {
        const nextObj = Object.create(null);
        setField(parent.container, key, nextObj);
        stack.push({ indent, container: nextObj, key });
      } else {
        setField(parent.container, key, parseScalar(valRaw));
      }
    }
  }

  return root;
}

function extractReceiptFromText(text, { decodeUnicode = false } = {}) {
  if (!text || typeof text !== 'string') return null;
  const fenceRegex = /```(?:ya?ml)?\s*\n([\s\S]*?)```/gi;
  let match;
  let lastYaml = null;
  while ((match = fenceRegex.exec(text)) !== null) {
    if (/^(?:receipt|"receipt"|'receipt')\s*:/m.test(match[1])) {
      if (lastYaml !== null) throw new SyntaxError('Mais de um bloco de recibo YAML.');
      lastYaml = match[1];
    }
  }
  // Hosts podem renderizar o retorno e remover a cerca Markdown ao repassá-lo.
  // Nesse caso, o bloco é a linha `receipt:` na coluna 0 e as linhas indentadas seguintes;
  // uma chave irmã (ex.: `step_delta:` na raiz) encerra o bloco e não é aceita.
  const rootKeys = text.match(/^(?:receipt|"receipt"|'receipt')\s*:/gm) || [];
  if (rootKeys.length > 1) throw new SyntaxError('Mais de um bloco de recibo YAML.');
  if (!lastYaml && rootKeys.length === 1) {
    const lines = text.replace(/\r\n/g, '\n').split('\n');
    const start = lines.findIndex((line) => /^(?:receipt|"receipt"|'receipt')\s*:/.test(line));
    const block = [lines[start]];
    for (const line of lines.slice(start + 1)) {
      if (line.trim() && !/^\s/.test(line)) break;
      block.push(line);
    }
    lastYaml = block.join('\n');
  }
  if (!lastYaml) return null;
  const parsed = parseSimpleYaml(lastYaml, { rejectDuplicateKeys: true, decodeUnicode });
  if (!isRecord(parsed.receipt)) throw new SyntaxError('Recibo YAML não é um mapa.');
  return parsed.receipt;
}

function extractCorrelationFromText(text, hookInput = {}) {
  const sessionIdMatch = text.match(/session_id\s*:\s*["']?([a-zA-Z0-9._-]+)["']?/);
  const traceIdMatch = text.match(/workflow_trace_id\s*:\s*["']?([a-zA-Z0-9._-]+)["']?/);
  const bannerMatch = text.match(/^Agente Ativo:\s*([a-z0-9-]+)/m);

  const sessionId =
      hookInput.session_id ||
      hookInput.sessionId ||
      (sessionIdMatch && sessionIdMatch[1]) ||
      'unknown-session';

  const workflowTraceId =
      hookInput.workflow_trace_id ||
      hookInput.workflowTraceId ||
      (traceIdMatch && traceIdMatch[1]) ||
      sessionId;

  return {
    session_id: String(sessionId),
    workflow_trace_id: sanitizeTraceId(workflowTraceId),
    banner_agent: bannerMatch ? `@${bannerMatch[1]}` : null,
  };
}

function readMarkdownFrontmatter(filePath) {
  try {
    if (!fs.statSync(filePath).isFile()) return null;
    const raw = fs.readFileSync(filePath, 'utf8').replace(/\r\n/g, '\n');
    if (!raw.startsWith('---\n')) return null;
    const endIdx = raw.indexOf('\n---\n', 4);
    if (endIdx === -1) return null;
    return parseSimpleYaml(raw.slice(4, endIdx));
  } catch {
    return null;
  }
}

function normalizeProjectPath(value) {
  if (typeof value !== 'string' || !value || /[:\x00-\x1f]/.test(value)) return null;
  const normalized = value.replace(/\\/g, '/').replace(/^\.\//, '');
  const parts = normalized.split('/');
  if (parts.some((part) => !part || part === '.' || part === '..' || /[. ]$/.test(part))) {
    return null;
  }
  return normalized;
}

function pathIsOutside(parent, candidate) {
  const relative = path.relative(parent, candidate);
  return relative === '..' || relative.startsWith('..' + path.sep) || path.isAbsolute(relative);
}

function resolveProjectPath(cwd, value) {
  const relative = normalizeProjectPath(value);
  if (!relative) return null;

  try {
    const root = fs.realpathSync.native(cwd);
    const candidate = path.join(root, relative);
    let ancestor = candidate;
    while (!fs.lstatSync(ancestor, { throwIfNoEntry: false })) {
      ancestor = path.dirname(ancestor);
    }
    const physicalAbsolute = path.resolve(fs.realpathSync.native(ancestor), path.relative(ancestor, candidate));
    if (pathIsOutside(root, physicalAbsolute)) return null;
    const physicalRelative = path.relative(root, physicalAbsolute).split(path.sep).join('/');
    return { relative, candidate, physicalRelative };
  } catch {
    return null;
  }
}

function unavailableObservation(reasonCode = 'adapter_unavailable') {
  return { state: 'unavailable', files: [], reasonCode };
}

function observedFiles(files) {
  return { state: files.length ? 'changed' : 'empty', files };
}

function observeGit(cwd) {
  try {
    // On Windows, Git and the hook input can spell the same path with different 8.3 aliases.
    const gitRoot = execFileSync('git', ['rev-parse', '--show-toplevel'], {
      cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'],
    }).trimEnd();
    if (path.relative(fs.realpathSync.native(cwd), fs.realpathSync.native(gitRoot))) {
      return unavailableObservation();
    }

    const out = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(
        execFileSync('git', ['status', '--porcelain=v1', '-z', '--renames', '-uall'], {
          cwd, stdio: ['ignore', 'pipe', 'ignore'],
        })
    );
    const records = out.split('\0');
    records.pop();
    const files = new Set();
    for (let index = 0; index < records.length; index += 1) {
      const record = records[index];
      const names = [record.slice(3)];
      if (/[RC]/.test(record.slice(0, 2))) names.push(records[++index]);
      for (const name of names) {
        // Git emits slash-separated names on all supported hosts.
        if (!name || name.includes('\\')) return unavailableObservation();
        if (!HARNESS_IGNORED_PREFIXES.some((prefix) => name.startsWith(prefix))) files.add(name);
      }
    }
    return observedFiles([...files]);
  } catch (error) {
    return unavailableObservation(error.code === 'ENOENT' ? 'capability_unavailable' : 'adapter_unavailable');
  }
}

function getGitChangedFiles(cwd) {
  return observeGit(cwd).files;
}

function fingerprintFile(cwd, relPath) {
  const scoped = resolveProjectPath(cwd, relPath);
  if (!scoped) return null;
  try {
    const stat = fs.lstatSync(scoped.candidate, { throwIfNoEntry: false });
    if (!stat) return 'DELETED';
    if (stat.isSymbolicLink()) return 'LINK:' + fs.readlinkSync(scoped.candidate);
    if (!stat.isFile()) return null;
    return crypto.createHash('sha1').update(fs.readFileSync(scoped.candidate)).digest('hex');
  } catch {
    return null;
  }
}

function captureTurnBaseline(cwd) {
  const observation = observeGit(cwd);
  const files = Object.fromEntries(observation.files.map((rel) => [rel, fingerprintFile(cwd, rel)]));
  const baselinePath = resolveProjectPath(cwd, BASELINE_REL_PATH);
  if (!baselinePath) return unavailableObservation();

  try {
    fs.mkdirSync(path.dirname(baselinePath.candidate), { recursive: true });
    fs.writeFileSync(
        baselinePath.candidate,
        JSON.stringify({ captured_at: new Date().toISOString(), state: observation.state, files }),
        'utf8'
    );
    return observation;
  } catch {
    return unavailableObservation();
  }
}

function removeTurnBaseline(cwd) {
  const baselinePath = resolveProjectPath(cwd, BASELINE_REL_PATH);
  if (!baselinePath) return;
  try {
    fs.rmSync(baselinePath.candidate, { force: true });
  } catch {
    // Limpeza de melhor esforço.
  }
}

function observeTurn(cwd, { consumeBaseline = true } = {}) {
  const current = observeGit(cwd);
  if (current.state === 'unavailable') return current;
  const baselinePath = resolveProjectPath(cwd, BASELINE_REL_PATH);
  if (!baselinePath) return unavailableObservation();

  try {
    if (!fs.lstatSync(baselinePath.candidate, { throwIfNoEntry: false })) return current;
    const baseline = JSON.parse(fs.readFileSync(baselinePath.candidate, 'utf8'));
    if (!baseline?.files || Array.isArray(baseline.files) || typeof baseline.files !== 'object'
        || baseline.state === 'unavailable') {
      return unavailableObservation();
    }
    const candidates = new Set([...current.files, ...Object.keys(baseline.files)]);
    const changed = [];
    for (const rel of candidates) {
      const before = baseline.files[rel];
      const after = fingerprintFile(cwd, rel);
      // Never use unreadable evidence to subtract a changed file.
      if (!Object.hasOwn(baseline.files, rel) || !before || !after || after !== before) changed.push(rel);
    }
    return observedFiles(changed);
  } catch {
    return unavailableObservation();
  } finally {
    if (consumeBaseline) removeTurnBaseline(cwd);
  }
}

function getTurnChangedFiles(cwd, options) {
  return observeTurn(cwd, options).files;
}

function matchesAllowedPattern(filePath, pattern) {
  const normFile = normalizeRelPath(filePath);
  const normPat = normalizeRelPath(pattern);
  if (!normPat) return false;
  if (normFile === normPat) return true;
  if (normPat.endsWith('/') && normFile.startsWith(normPat)) return true;
  if (normPat.includes('*')) {
    const escaped = normPat
        .replace(/[.+^${}()|[\]\\]/g, '\\$&')
        .replace(/\*\*\//g, '.__GLOBSTAR_DIR__.')
        .replace(/\*\*/g, '.__GLOBSTAR__.')
        .replace(/\*/g, '[^/]*')
        .replace(/\.__GLOBSTAR_DIR__\./g, '(?:.+/)?')
        .replace(/\.__GLOBSTAR__\./g, '.*');
    return new RegExp(`^${escaped}$`).test(normFile);
  }
  return false;
}

function checkAllowedFiles(touchedFiles, allowedFiles) {
  if (!Array.isArray(allowedFiles)) {
    return { within_allowed_files: true, out_of_scope_files: [] };
  }
  if (allowedFiles.length === 0) {
    return {
      within_allowed_files: touchedFiles.length === 0,
      out_of_scope_files: [...touchedFiles],
    };
  }
  const outOfScope = touchedFiles.filter(
      (f) => !allowedFiles.some((pat) => matchesAllowedPattern(f, pat))
  );
  return {
    within_allowed_files: outOfScope.length === 0,
    out_of_scope_files: outOfScope,
  };
}

function isAllowedPattern(value) {
  return typeof value === 'string' && Boolean(normalizeProjectPath(value.trim().replace(/[/\\]$/, '')));
}

function isDocsOnlyPath(relative) {
  return relative === 'README.md' || relative === 'CHANGELOG.md'
      || (relative.startsWith('docs/') && !relative.startsWith('docs/plans/')
          && /\.(?:md|mdx|rst|txt|adoc)$/i.test(relative));
}

function isEligiblePlanPath(relative, touchedFiles) {
  const kind = /^docs\/plans\/(implementation|test-strategy|governance)\/[^/]+\.md$/.exec(relative)?.[1];
  if (kind === 'implementation') return true;
  if (!touchedFiles.length) return false;
  if (kind === 'test-strategy') {
    return touchedFiles.every((file) => /(?:^|\/)tests\//.test(file));
  }
  return kind === 'governance' && touchedFiles.every((file) =>
    file === 'AGENTS.md' || file === 'CLAUDE.md'
    || /^(?:\.github\/(?:agents|hooks|instructions|prompts|skills)\/|docs\/plans\/|tools\/hooks\/)/.test(file)
  );
}

const isRecord = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const isText = (value) => typeof value === 'string' && value.trim().length > 0;
const isTextList = (value) => Array.isArray(value) && value.every(isText);

function receiptDispatchModeReason(mode, mutates) {
  if (!VALID_MODES.has(mode)) return 'receipt_invalid';
  if (mode === 'mutation' && mutates === false) return 'read_only';
  return 'allowed';
}

function receiptPlanConformanceReason(conformance) {
  if (!isRecord(conformance)
      || typeof conformance.within_allowed_files !== 'boolean'
      || !isTextList(conformance.out_of_scope_files)) {
    return 'receipt_invalid';
  }
  return !conformance.within_allowed_files || conformance.out_of_scope_files.length > 0
    ? 'plan_drift_detected'
    : 'allowed';
}

function structuredBlockReasonErrors(receipt) {
  const hasCode = Object.hasOwn(receipt, 'block_reason_code');
  const hasDetail = Object.hasOwn(receipt, 'block_reason_detail');
  if (!hasCode && !hasDetail) return [];
  const errors = [];
  if (!['blocked', 'failed'].includes(receipt.status) || !isText(receipt.block_reason_code)
      || !/^[A-Za-z][A-Za-z0-9_]*$/.test(receipt.block_reason_code)) errors.push('block_reason_code');
  if (!isText(receipt.block_reason_detail)) errors.push('block_reason_detail');
  return errors;
}

function validateReceiptPayload({ receipt, cwd, gitChangedFiles }) {
  const errors = [];

  if (!isRecord(receipt)) {
    errors.push(
        'R-068: Bloco YAML `receipt:` obrigatório ausente na conclusão da etapa.'
    );
    return { valid: false, errors, driftDetected: false, reasonCode: 'receipt_required', touchedCount: (gitChangedFiles || []).length };
  }

  for (const field of REQUIRED_RECEIPT_FIELDS) {
    const valid = field === 'n' || field === 'handoff_seq'
        ? Number.isSafeInteger(receipt[field]) : isText(receipt[field]);
    if (!valid) {
      errors.push(`R-068: Campo obrigatório 'receipt.${field}' ausente, vazio ou com tipo inválido.`);
    }
  }

  if (typeof receipt.agent === 'string') {
    if (!/^@[a-z0-9-]+$/.test(receipt.agent)) {
      errors.push(
          `R-068: 'receipt.agent' inválido ('${receipt.agent}'); esperado padrão '^@[a-z0-9-]+$'.`
      );
    }
    if (receipt.agent.startsWith('@specialist-')) {
      errors.push(
          `Invariante 7: Slug genérico proibido em 'receipt.agent' ('${receipt.agent}'). Use o nome concreto do catálogo.`
      );
    }
  }

  if (receipt.status && !VALID_STATUS.has(receipt.status)) {
    errors.push(
        "R-068: 'receipt.status' inválido; valores permitidos: done, failed, blocked."
    );
  }

  for (const field of structuredBlockReasonErrors(receipt)) {
    errors.push(`R-068: Campo estruturado 'receipt.${field}' inválido.`);
  }
  let driftDetected = false;
  const hasDeltaObj = isRecord(receipt.step_delta);
  const delta = hasDeltaObj ? receipt.step_delta : {};

  if (receipt.status === 'done') {
    if (!hasDeltaObj) {
      errors.push(
          "R-068: 'receipt.step_delta' é obrigatório quando 'status == done'."
      );
      return { valid: false, errors, driftDetected, reasonCode: 'receipt_invalid', touchedCount: (gitChangedFiles || []).length };
    }

    if (!VALID_MODES.has(delta.mode)) {
      errors.push(
          "R-068: 'step_delta.mode' inválido; esperado 'mutation' ou 'readonly_analysis'."
      );
    }

    if (!isText(delta.notes_for_next_step)) {
      errors.push("R-068: 'step_delta.notes_for_next_step' deve ser texto não vazio.");
    }

    const listFields = [
      'files_modified',
      'files_created',
      'exports_and_signatures',
    ];
    for (const lf of listFields) {
      const arr = Array.isArray(delta[lf]) ? delta[lf] : [];
      if (arr.length > MAX_INLINE_ITEMS) {
        errors.push(
            `R-068: 'step_delta.${lf}' excedeu o teto de ${MAX_INLINE_ITEMS} itens inline (${arr.length}). Use overflow_ref.`
        );
      }
    }

    const conformanceReason = receiptPlanConformanceReason(delta.plan_conformance);
    if (conformanceReason === 'receipt_invalid') {
      errors.push("R-068: 'step_delta.plan_conformance' exige booleano e lista de caminhos.");
    } else if (conformanceReason === 'plan_drift_detected') {
      driftDetected = true;
      errors.push('R-064 (plan_drift_detected): Conformidade de escopo negada no recibo.');
    }
  }

  const declaredModified = Array.isArray(delta.files_modified)
      ? delta.files_modified.map((item) =>
          typeof item === 'string' ? item : item && item.path
      )
      : [];
  const declaredCreated = Array.isArray(delta.files_created)
      ? delta.files_created.map((item) =>
          typeof item === 'string' ? item : item && item.path
      )
      : [];

  const touchedPaths = [...new Set([...declaredModified, ...declaredCreated, ...(gitChangedFiles || [])])];
  const scopedPaths = touchedPaths.map((file) => resolveProjectPath(cwd, file));
  if (scopedPaths.includes(null)) {
    errors.push('R-064: Caminho da etapa inválido ou fora da raiz do projeto.');
    return { valid: false, errors, driftDetected: true, touchedCount: touchedPaths.length, reasonCode: 'path_outside_scope' };
  }

  const allTouched = [...new Set(scopedPaths.flatMap(({ relative, physicalRelative }) => [relative, physicalRelative]))];
  let reasonCode;
  if (delta.mode === 'readonly_analysis' && allTouched.length > 0) {
    reasonCode = 'read_only';
    errors.push(
        `R-056/R-068: Agente 'readonly_analysis' não pode mutar arquivos (${allTouched.join(', ')}).`
    );
  }

  if (Array.isArray(delta.target_files) && delta.target_files.length > 0 && allTouched.length > 0) {
    const taskScopeCheck = checkAllowedFiles(allTouched, delta.target_files);
    if (!taskScopeCheck.within_allowed_files) {
      reasonCode ||= 'outside_allowed_files';
      driftDetected = true;
      errors.push(
          `R-068 (micro_task_scope_violation): Mutação fora de target_files da micro-tarefa${delta.task_id ? ` '${delta.task_id}'` : ''}: ${taskScopeCheck.out_of_scope_files.join(', ')}`
      );
    }
  }

  const requiresPlan = allTouched.some((file) => !isDocsOnlyPath(file))
      || (delta.mode === 'mutation' && allTouched.length === 0);
  const planRef = receipt.plan_ref;
  if (planRef && planRef !== 'N/A') {
    const scopedPlan = resolveProjectPath(cwd, planRef);
    if (!scopedPlan) {
      reasonCode ||= 'path_outside_scope';
      driftDetected = true;
      errors.push('R-064: O plano precisa estar dentro da raiz do projeto.');
    } else if (requiresPlan && (!isEligiblePlanPath(scopedPlan.relative, allTouched)
        || !isEligiblePlanPath(scopedPlan.physicalRelative, allTouched))) {
      reasonCode ||= 'plan_required';
      errors.push('R-064: O tipo do plano físico não cobre o efeito da etapa.');
    } else {
      const fm = readMarkdownFrontmatter(scopedPlan.candidate);
      if (!fm) {
        reasonCode ||= 'plan_required';
        errors.push('R-064: Plano referenciado não encontrado ou sem frontmatter válido.');
      } else {
        const execStatus = VALID_PLAN_EXEC_STATUS.has(fm.status);
        if (
            (requiresPlan && fm.approved !== true)
            || ((receipt.status === 'done' || allTouched.length > 0 || requiresPlan) && !execStatus)
        ) {
          reasonCode ||= 'plan_required';
          errors.push(
              `R-064: Plano em status '${fm.status || 'AUSENTE'}' ou inelegível; exige plano apto em 'APPROVED' ou 'IN_PROGRESS'.`
          );
        }
        if (requiresPlan && (!Array.isArray(fm.allowed_files) || !fm.allowed_files.every(isAllowedPattern))) {
          reasonCode ||= 'outside_allowed_files';
          driftDetected = true;
          errors.push('R-064: Mutação de código exige allowed_files declarado no plano físico.');
        }
        if (Array.isArray(fm.allowed_files) && allTouched.length > 0) {
          const scopeCheck = checkAllowedFiles(allTouched, fm.allowed_files);
          if (!scopeCheck.within_allowed_files) {
            reasonCode ||= 'outside_allowed_files';
            driftDetected = true;
            errors.push(
                `R-064 (plan_drift_detected): Mutação detectada fora de allowed_files do plano: ${scopeCheck.out_of_scope_files.join(', ')}`
            );
          }
        }
      }
    }
  } else if (requiresPlan) {
    reasonCode ||= 'plan_required';
    errors.push('R-064: Mutação de código exige plano de implementação físico aprovado.');
  }

  return {
    valid: errors.length === 0,
    errors,
    driftDetected,
    touchedCount: touchedPaths.length,
    reasonCode: reasonCode ?? (driftDetected ? 'plan_drift_detected' : errors.length ? 'receipt_invalid' : 'allowed'),
  };
}

function parseReceipt(text) {
  try {
    return { receipt: extractReceiptFromText(text), error: null };
  } catch {
    return { receipt: null, error: 'R-068: Bloco YAML de recibo inválido ou ambíguo.' };
  }
}

// O chamador deve vincular o texto ao evento real e fornecer o despacho e a observação
// do runtime, não valores declarados no próprio recibo. Não altera estado do workflow.
const PROFILE_NOTE_RE = new RegExp(
  '^Perfil: (?:FAST|STANDARD|STRICT) \\| Risco: (?:LOW|MODERATE|HIGH|CRITICAL|UNKNOWN)'
  + ' \\| Status: (?:CONFIRMED|PROVISIONAL)$',
);

function matchesCapabilityReceipt(receipt, stage, trace) {
  const version = stage?.agent_mode_contract;
  if (version === undefined) {
    return !Object.hasOwn(receipt, 'agent_mode') && !Object.hasOwn(receipt, 'agent_mode_contract');
  }
  const mode = stage.agent_modes?.[receipt.agent];
  return version === 1 && receipt.agent_mode_contract === version
    && typeof mode === 'string' && receipt.agent_mode === mode
    && typeof trace === 'string' && trace.length > 0 && receipt.workflow_trace_id === trace
    && typeof stage.step_id === 'string' && receipt.step_id === stage.step_id;
}

function validateDispatchReceipt({
  expected, eventTrace, text, cwd, gitChangedFiles, advisoryOnly = false, profileNote = null,
}) {
  if (!isRecord(expected) || !isText(expected.trace) || !isText(expected.agent)
      || !Number.isSafeInteger(expected.n) || !Number.isSafeInteger(expected.handoff_seq)
      || !isTextList(gitChangedFiles)) {
    return { canAdvance: false, reasonCode: 'adapter_unavailable' };
  }
  if (eventTrace !== expected.trace) {
    return { canAdvance: false, reasonCode: 'receipt_dispatch_mismatch' };
  }
  const { receipt, error } = parseReceipt(text);
  if (error) return { canAdvance: false, reasonCode: 'receipt_invalid' };
  if (receipt && !matchesCapabilityReceipt(receipt, expected, expected.trace)) {
    return { canAdvance: false, reasonCode: 'receipt_mode_mismatch' };
  }
  if (advisoryOnly && receipt) {
    if (receipt.workflow_trace_id !== expected.trace) {
      return { canAdvance: false, reasonCode: 'receipt_dispatch_mismatch' };
    }
    const delta = receipt.step_delta;
    if (receipt.plan_ref !== 'N/A' || delta?.mode !== 'readonly_analysis'
        || ![delta.files_modified, delta.files_created].every(
            (files) => Array.isArray(files) && files.length === 0)) {
      return { canAdvance: false, reasonCode: 'receipt_not_advisory' };
    }
  }
  // A dispatcher can attest the stage. The standalone Stop event does not supply this fact.
  if (receipt?.status === 'done' && typeof expected.mutates === 'boolean') {
    const reasonCode = receiptDispatchModeReason(receipt.step_delta?.mode, expected.mutates);
    if (reasonCode !== 'allowed') return { canAdvance: false, reasonCode };
  }
  const result = validateReceiptPayload({ receipt, cwd, gitChangedFiles });
  if (!result.valid) return { canAdvance: false, reasonCode: result.reasonCode };
  if (!['n', 'agent', 'handoff_seq'].every((key) => receipt[key] === expected[key])) {
    return { canAdvance: false, reasonCode: 'receipt_dispatch_mismatch' };
  }
  // A nota esperada vem da avaliação registrada pelo servidor para o trace, não do recibo.
  // Comprova consistência com essa avaliação, não que o especialista aplicou o perfil.
  if (advisoryOnly && receipt.status === 'done') {
    if (typeof profileNote !== 'string' || !PROFILE_NOTE_RE.test(profileNote)) {
      return { canAdvance: false, reasonCode: 'profile_not_assessed' };
    }
    const notes = receipt.step_delta.notes_for_next_step;
    if (!(notes === profileNote || notes.startsWith(`${profileNote}\n`)
        || notes.startsWith(`${profileNote} `))) {
      return { canAdvance: false, reasonCode: 'receipt_profile_mismatch' };
    }
  }
  return receipt.status === 'done'
      ? { canAdvance: true, reasonCode: 'allowed' }
      : { canAdvance: false, reasonCode: 'receipt_not_done' };
}

function appendAuditLog({ cwd, hookEvent, correlation, receipt, validationResult, decision, observation }) {
  try {
    const delta = (receipt && receipt.step_delta) || {};
    const conformance = delta.plan_conformance || {};
    const withinAllowed =
        validationResult.driftDetected
            ? false
            : typeof conformance.within_allowed_files === 'boolean'
            ? conformance.within_allowed_files
            : true;

    const entry = {
      timestamp: new Date().toISOString(),
      event: hookEvent || 'stop',
      session_id: correlation.session_id,
      workflow_trace_id: correlation.workflow_trace_id,
      etapa: receipt && receipt.n !== undefined ? receipt.n : null,
      task_id: delta.task_id || null,
      agent: (receipt && receipt.agent) || correlation.banner_agent || 'unknown',
      status: (receipt && receipt.status) || (decision === 'approve' ? 'done' : 'blocked'),
      mode: delta.mode || 'readonly_analysis',
      plan_ref: (receipt && receipt.plan_ref) || 'N/A',
      files_touched_count: validationResult.touchedCount || 0,
      within_allowed_files: withinAllowed,
      overflow_ref: delta.overflow_ref || 'N/A',
      decision,
      reason_code: validationResult.reasonCode,
      git_observation: observation,
      drift_detected: Boolean(validationResult.driftDetected),
      errors: validationResult.errors || [],
    };

    const auditFile = resolveProjectPath(cwd, AUDIT_DIR_REL_PATH + '/' + correlation.workflow_trace_id + '.jsonl');
    if (!auditFile) return;
    fs.mkdirSync(path.dirname(auditFile.candidate), { recursive: true });
    fs.appendFileSync(auditFile.candidate, JSON.stringify(entry) + '\n', 'utf8');
  } catch {
    // Nunca interromper execução se o disco estiver readonly
  }
}

function extractAssistantText(hookInput) {
  if (!hookInput || typeof hookInput !== 'object') return '';
  const candidates = [
    hookInput.last_assistant_message,
    hookInput.lastAssistantMessage,
    hookInput.assistant_message,
    hookInput.output,
    hookInput.response,
    hookInput.message && hookInput.message.content,
  ];
  for (const c of candidates) {
    if (typeof c === 'string' && c.trim()) return c;
  }
  return '';
}

function runHook(rawStdin, defaultCwd = process.cwd()) {
  let hookInput;
  try {
    hookInput = JSON.parse(rawStdin);
    if (!hookInput || typeof hookInput !== 'object' || Array.isArray(hookInput)
        || (hookInput.cwd != null && typeof hookInput.cwd !== 'string')) {
      throw new TypeError('Invalid hook payload');
    }
  } catch {
    const error = 'R-068: O host não entregou um evento Stop verificável.';
    return {
      exitCode: 2,
      output: {
        decision: 'block',
        reason_code: 'adapter_unavailable',
        git_observation: 'unavailable',
        reason: 'RECEIPT_VALIDATION_FAILED (R-068): ' + error,
        drift_detected: false,
        errors: [error],
      },
    };
  }

  const cwd = hookInput.cwd ? path.resolve(hookInput.cwd) : defaultCwd;
  const eventLower = String(hookInput.hook_event_name || hookInput.hookEventName || '').toLowerCase();
  const isSubagentStop = eventLower === 'subagentstop';

  if (eventLower === 'subagentstart') {
    const observation = captureTurnBaseline(cwd);
    return {
      exitCode: 0,
      output: {
        decision: 'approve',
        reason_code: observation.reasonCode ?? 'baseline_captured',
        git_observation: observation.state,
      },
    };
  }

  if (hookInput.stop_hook_active === true || hookInput.stopHookActive === true) {
    return {
      exitCode: 0,
      output: { decision: 'approve' },
    };
  }

  const assistantText = extractAssistantText(hookInput);
  const correlation = extractCorrelationFromText(assistantText, hookInput);
  const { receipt, error: receiptError } = parseReceipt(assistantText);
  const observation = observeTurn(cwd, { consumeBaseline: false });
  const gitChangedFiles = observation.files;
  const isDocsSummary = !receipt && eventLower === 'stop' && observation.state === 'changed'
      && /^\s*workflow_tracking\s*:/m.test(assistantText)
      && gitChangedFiles.every((file) => {
        const scoped = resolveProjectPath(cwd, file);
        return scoped && isDocsOnlyPath(scoped.relative) && isDocsOnlyPath(scoped.physicalRelative);
      });

  if (!receipt && !receiptError && (observation.state === 'empty' || isDocsSummary)) {
    if (!isSubagentStop) removeTurnBaseline(cwd);
    return {
      exitCode: 0,
      output: { decision: 'approve', reason_code: 'allowed', git_observation: observation.state },
    };
  }

  const result = observation.state === 'unavailable'
      ? {
        valid: false,
        errors: ['R-068: Observação Git indisponível para verificar o efeito do turno.'],
        driftDetected: false,
        touchedCount: 0,
        reasonCode: observation.reasonCode,
      }
      : receiptError
        ? { valid: false, errors: [receiptError], driftDetected: false,
          touchedCount: gitChangedFiles.length, reasonCode: 'receipt_invalid' }
        : validateReceiptPayload({ receipt, cwd, gitChangedFiles });

  const decision = result.valid ? 'approve' : 'block';
  appendAuditLog({
    cwd,
    hookEvent: eventLower || 'stop',
    correlation,
    receipt,
    validationResult: result,
    decision,
    observation: observation.state,
  });
  const output = { decision, reason_code: result.reasonCode, git_observation: observation.state };
  if (result.valid) {
    if (isSubagentStop) {
      captureTurnBaseline(cwd);
    } else {
      removeTurnBaseline(cwd);
    }
    return { exitCode: 0, output };
  }

  const prefix = result.driftDetected
      ? 'PLAN_DRIFT_DETECTED (R-064)'
      : 'RECEIPT_VALIDATION_FAILED (R-068)';
  return {
    exitCode: 2,
    output: {
      ...output,
      reason: prefix + ': ' + result.errors.join(' | '),
      drift_detected: result.driftDetected,
      errors: result.errors,
    },
  };
}

if (require.main === module) {
  let stdinData = '';
  process.stdin.setEncoding('utf8');
  process.stdin.on('data', (chunk) => {
    stdinData += chunk;
  });
  process.stdin.on('end', () => {
    const res = runHook(stdinData, process.cwd());
    process.stdout.write(`${JSON.stringify(res.output)}\n`);
    process.exit(res.exitCode);
  });
}

module.exports = {
  parseSimpleYaml,
  extractReceiptFromText,
  readMarkdownFrontmatter,
  getGitChangedFiles,
  captureTurnBaseline,
  getTurnChangedFiles,
  checkAllowedFiles,
  validateReceiptPayload,
  structuredBlockReasonErrors,
  normalizeProjectPath,
  receiptDispatchModeReason,
  receiptPlanConformanceReason,
  validateDispatchReceipt,
  matchesCapabilityReceipt,
  appendAuditLog,
  runHook,
};