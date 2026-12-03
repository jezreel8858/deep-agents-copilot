-- Schema SQLite v4 para o pipeline de geração e avaliação sintética (synth-*).
-- Aplicado via migrar_conexao() sem executescript().

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

CREATE TABLE IF NOT EXISTS schema_meta (
  key   TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
INSERT OR IGNORE INTO schema_meta (key, value) VALUES ('schema_version', '5');

CREATE TABLE IF NOT EXISTS synth_runs (
  run_id                 TEXT PRIMARY KEY,
  kind                   TEXT NOT NULL CHECK (kind IN ('generate','eval','export','promote','skill_ab')),
  parent_run_id          TEXT REFERENCES synth_runs(run_id),
  started_at             TEXT NOT NULL,
  finished_at            TEXT,
  status                 TEXT NOT NULL CHECK (status IN ('running','completed','neutral','failed')),
  motivo                 TEXT,
  generator              TEXT CHECK (generator IN ('sdk','template')),
  model                  TEXT,
  rng_seed               INTEGER,
  params_json            TEXT NOT NULL DEFAULT '{}',
  router_agent_sha256    TEXT,
  golden_set_sha256      TEXT,
  routing_graph_sha256   TEXT,
  premium_requests_used  INTEGER NOT NULL DEFAULT 0,
  n_candidates           INTEGER NOT NULL DEFAULT 0,
  n_rejected_hash        INTEGER NOT NULL DEFAULT 0,
  n_rejected_similarity  INTEGER NOT NULL DEFAULT 0,
  n_rejected_override    INTEGER NOT NULL DEFAULT 0,
  n_accepted             INTEGER NOT NULL DEFAULT 0,
  trace_id               TEXT
);

CREATE TABLE IF NOT EXISTS synth_prompts (
  prompt_id              TEXT PRIMARY KEY,
  run_id                 TEXT NOT NULL REFERENCES synth_runs(run_id),
  text                   TEXT NOT NULL,
  text_norm              TEXT NOT NULL,
  sha256                 TEXT NOT NULL UNIQUE,
  expected_route         TEXT NOT NULL,
  agente_alvo            TEXT NOT NULL,
  dimensao_perturbacao   TEXT NOT NULL,
  seed_case_id           TEXT,
  seed_source            TEXT NOT NULL DEFAULT 'manual',
  graph_edge_id          TEXT NULL,
  graph_edge_resolution  TEXT NULL,
  expected_workflow      TEXT NULL,
  graph_workflow_id      TEXT NULL,
  max_similarity         REAL NOT NULL,
  nearest_ref            TEXT,
  created_at             TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_prompts_stratum
  ON synth_prompts(agente_alvo, dimensao_perturbacao);

CREATE INDEX IF NOT EXISTS ix_prompts_graph_edge
  ON synth_prompts(graph_edge_id);

CREATE INDEX IF NOT EXISTS ix_synth_prompts_graph_workflow
  ON synth_prompts(graph_workflow_id);

CREATE TABLE IF NOT EXISTS synth_evaluations (
  eval_id                    TEXT PRIMARY KEY,
  run_id                     TEXT NOT NULL REFERENCES synth_runs(run_id),
  prompt_id                  TEXT NOT NULL REFERENCES synth_prompts(prompt_id),
  observed_route             TEXT,
  route_source               TEXT CHECK (verdict = 'unparseable' OR route_source IN ('tool_hook', 'text_banner')),
  observed_workflow          TEXT,
  observed_etapa             INTEGER,
  workflow_source            TEXT,
  workflow_route_consistent  INTEGER,
  verdict                    TEXT NOT NULL CHECK (verdict IN ('matched','mismatched','unparseable','error')),
  passed                     INTEGER NOT NULL CHECK (passed IN (0,1)),
  response_excerpt           TEXT,
  latency_ms                 INTEGER,
  premium_requests           INTEGER NOT NULL DEFAULT 0,
  error                      TEXT,
  model_evidence_json        TEXT,
  created_at                 TEXT NOT NULL,
  UNIQUE (run_id, prompt_id)
);

CREATE INDEX IF NOT EXISTS ix_eval_failed
  ON synth_evaluations(passed, run_id);

CREATE TABLE IF NOT EXISTS synth_skill_ab_evals (
  skill_eval_id          TEXT PRIMARY KEY,
  run_id                 TEXT NOT NULL REFERENCES synth_runs(run_id),
  case_id                TEXT NOT NULL,
  skill_name             TEXT NOT NULL,
  skill_sha256           TEXT,
  mode                   TEXT NOT NULL DEFAULT 'offline' CHECK (mode IN ('offline','sdk')),
  baseline_score         REAL NOT NULL,
  treatment_score        REAL NOT NULL,
  delta_utility          REAL NOT NULL,
  min_delta_utility      REAL NOT NULL DEFAULT 0.05,
  redundant              INTEGER NOT NULL CHECK (redundant IN (0,1)),
  passed                 INTEGER NOT NULL CHECK (passed IN (0,1)),
  missing_clauses_json   TEXT NOT NULL DEFAULT '[]',
  triggered_anti_json    TEXT NOT NULL DEFAULT '[]',
  latency_ms             INTEGER,
  premium_requests       INTEGER NOT NULL DEFAULT 0,
  created_at             TEXT NOT NULL,
  UNIQUE (run_id, case_id)
);

CREATE INDEX IF NOT EXISTS ix_skill_ab_skill_name
  ON synth_skill_ab_evals(skill_name, created_at);

CREATE TABLE IF NOT EXISTS synth_exports (
  export_id              TEXT PRIMARY KEY,
  prompt_id              TEXT NOT NULL REFERENCES synth_prompts(prompt_id),
  eval_id                TEXT REFERENCES synth_evaluations(eval_id),
  silver_path            TEXT NOT NULL,
  silver_case_id         TEXT NOT NULL UNIQUE,
  promoted_path          TEXT,
  status                 TEXT NOT NULL CHECK (status IN ('silver','promoted','discarded')),
  exported_at            TEXT NOT NULL,
  decided_at             TEXT
);

CREATE TABLE IF NOT EXISTS routing_graph_edges (
  snapshot_sha256        TEXT NOT NULL,
  edge_id                TEXT NOT NULL,
  de                     TEXT NOT NULL,
  para                   TEXT NOT NULL,
  tipo                   TEXT NOT NULL,
  regra                  TEXT,
  prioridade             REAL,
  threshold_score        REAL,
  nivel_routing          TEXT,
  keywords_json          TEXT NOT NULL DEFAULT '[]',
  valida                 INTEGER NOT NULL CHECK (valida IN (0,1)),
  PRIMARY KEY (snapshot_sha256, edge_id)
);

CREATE TABLE IF NOT EXISTS routing_graph_workflows (
  workflow_id            TEXT NOT NULL,
  graph_sha256           TEXT NOT NULL,
  nome                   TEXT NOT NULL,
  fast_path              INTEGER NOT NULL DEFAULT 0,
  gatilhos_json          TEXT NOT NULL DEFAULT '[]',
  etapa1_padroes_json    TEXT NOT NULL DEFAULT '[]',
  workflow_hash          TEXT NOT NULL,
  PRIMARY KEY (workflow_id, graph_sha256)
);

CREATE TABLE IF NOT EXISTS synth_diagnostics (
  diagnostic_id          TEXT PRIMARY KEY,
  eval_run_id            TEXT NOT NULL REFERENCES synth_runs(run_id),
  routing_graph_sha256   TEXT NOT NULL,
  router_agent_sha256    TEXT,
  golden_set_sha256      TEXT,
  created_at             TEXT NOT NULL,
  yaml_path              TEXT,
  md_path                TEXT,
  metrics_json           TEXT NOT NULL,
  n_suggestions          INTEGER NOT NULL DEFAULT 0
);

PRAGMA user_version = 5;