"""Moldes de pipeline (§ 4.3 item 6): agents do catálogo, gate na 1ª mutação e ordem canônica."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS_DIR = REPO_ROOT / ".github" / "agents" / "workflows"
TEMPLATES = json.loads((WORKFLOWS_DIR / "pipeline-templates.json").read_text(encoding="utf-8"))
CATALOG = yaml.safe_load((REPO_ROOT / ".github" / "agents" / "catalog.yaml").read_text(encoding="utf-8"))
GRAPH = yaml.safe_load((REPO_ROOT / ".github" / "agents" / "routing-graph.yaml").read_text(encoding="utf-8"))
PERFIS = {"FAST", "STANDARD", "STRICT"}
CAMPOS = {
    "agent_mode", "alternative_agent_modes", "selectable_agent_modes", "output_contracts", "nome", "agent", "mutates", "min_profile", "impacts", "condicao", "alternativas"}
CAMPOS = CAMPOS | {"effect_class", "graph_mode", "graph_when", "graph_optional", "graph_inputs"}


def _nomes(workflow: str) -> list[str]:
    return [e["nome"] for e in TEMPLATES["workflows"][workflow]["stages"]]


def test_todo_workflow_do_grafo_tem_molde() -> None:
    """Sem molde o router teria de compor etapas à mão; todo workflow canônico e o auxiliar têm molde."""
    canonicos = {w["id"] for w in GRAPH["workflows"]}
    assert canonicos | {"WORKFLOW-UI-LAYOUT"} == set(TEMPLATES["workflows"])


@pytest.mark.parametrize("workflow", sorted(TEMPLATES["workflows"]))
def test_molde_usa_um_agent_do_catalogo_por_etapa(workflow: str) -> None:
    molde = TEMPLATES["workflows"][workflow]
    assert set(molde) <= {"stages", "consultivo"}, workflow
    etapas = molde["stages"]
    assert (WORKFLOWS_DIR / f"{workflow.lower()}.md").exists(), workflow
    produtores_anteriores = set()
    for etapa in etapas:
        assert set(etapa) <= CAMPOS and {"nome", "agent"} <= set(etapa), etapa
        for slug in [etapa["agent"], *etapa.get("alternativas", [])]:
            assert slug.startswith("@") and slug[1:] in CATALOG["agents"], etapa
        assert etapa["agent"] not in etapa.get("alternativas", []), etapa
        assert etapa.get("min_profile", "FAST") in PERFIS, etapa
        for agent, modes in etapa.get("selectable_agent_modes", {}).items():
            assert molde.get("consultivo") and not etapa.get("mutates"), etapa
            assert agent in [etapa["agent"], *etapa.get("alternativas", [])], etapa
            catalog_agent = CATALOG["agents"][agent[1:]]
            assert set(modes) <= {catalog_agent["default_mode"], *catalog_agent.get("modes", {})}, etapa
        if "graph_inputs" in etapa:
            dependencias = etapa["graph_inputs"]
            assert isinstance(dependencias, list) and dependencias
            assert len(dependencias) == len(set(dependencias))
            assert set(dependencias) <= produtores_anteriores, etapa
        if "graph_mode" in etapa or "graph_inputs" in etapa:
            produtores_anteriores.add(etapa["nome"])
        if any(key in etapa for key in ("graph_mode", "graph_when", "graph_optional")):
            assert etapa["agent"] == "@codegraph-engine" and not etapa.get("mutates"), etapa
            assert etapa["graph_when"] in {"target", "code", "structural", "always"}, etapa
            assert etapa["graph_mode"] in {
                "context_grounding", "impact_analysis", "architecture_analysis", "structural_delta",
                "migration_validation",
            }, etapa
            assert type(etapa.get("graph_optional", False)) is bool, etapa
            if etapa.get("graph_optional"):
                assert workflow == "WORKFLOW-RELEASE-READINESS" and etapa["graph_mode"] == "structural_delta"
    nomes = [e["nome"] for e in etapas]
    assert len(nomes) == len(set(nomes)), workflow
    mutativas = [i for i, e in enumerate(etapas) if e.get("mutates")]
    if molde.get("consultivo"):
        assert not mutativas, f"{workflow}: consultivo com etapa mutativa"
        return
    assert mutativas, f"{workflow}: sem etapa mutativa"
    antes = [e["agent"] for e in etapas[: mutativas[0]]]
    if "@docs-engineer" in antes:
        assert antes.index("@docs-engineer") < antes.index("@plan-critic"), workflow


def test_refatoracao_caracteriza_antes_de_mutar_e_revisa_no_fim() -> None:
    nomes = _nomes("WORKFLOW-REFACTORING")
    assert nomes.index("plan_review") < nomes.index("characterization_tests") < nomes.index("refactor_execution")
    assert nomes[-4:] == ["ground_truth_validation", "structural_impact_gate", "code_review", "security_review"]


def test_feature_cobre_tdd_e_test_last_sem_reordenar() -> None:
    nomes = _nomes("WORKFLOW-FEATURE-DEVELOPMENT")
    assert nomes.index("revisao_plano") < nomes.index("testes_red") < nomes.index("implementacao")
    assert nomes.index("implementacao") < nomes.index("testes_pos_implementacao") < nomes.index("revisao_codigo")


def test_analise_tecnica_troca_especialista_so_por_lista_fechada() -> None:
    etapa = next(e for e in TEMPLATES["workflows"]["WORKFLOW-TECHNICAL-ANALYSIS"]["stages"] if e["nome"] == "parecer_tecnico")
    assert etapa["agent"] == "@arch-advisor"
    assert "@code-review" in etapa["alternativas"]


def test_modos_das_etapas_correspondem_ao_catalogo():
    assert TEMPLATES["agent_mode_contract"] == 1
    for workflow in TEMPLATES["workflows"].values():
        for stage in workflow["stages"]:
            alternatives = stage.get("alternative_agent_modes", {})
            assert set(alternatives) == set(stage.get("alternativas", []))
            for agent, mode in {stage["agent"]: stage["agent_mode"], **alternatives}.items():
                item = CATALOG["agents"][agent.removeprefix("@")]
                assert mode in {item["default_mode"], *item.get("modes", {})}



@pytest.mark.parametrize("profile", sorted(PERFIS))
@pytest.mark.parametrize("mode", ["performance", "compliance", "devops", "adr", "somente_estilo"])
def test_compilation_preserves_consultative_router_mode(monkeypatch, profile, mode):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "tools/headless-governance-runner/src"))
    from governance_runner.routing.graph_policy import compile_for_root, receipt_matches_dispatch

    request = {"agent": "code-review", "mode": mode}
    workflow = "WORKFLOW-TECHNICAL-ANALYSIS"
    pipeline = compile_for_root(
        REPO_ROOT, workflow, profile, (), {"kind": "conceptual"},
        workflow_trace_id="trace", requested_capability=request,
    )["pipeline"]
    stage = next(step for step in pipeline["etapas"] if step["step_id"] == "parecer_tecnico")
    receipt = {"agent_mode_contract": 1, "agent_mode": mode, "workflow_trace_id": "trace",
               "step_id": stage["step_id"], "agent": "@code-review"}
    assert stage["agent_modes"] == {"@code-review": mode}
    assert "alternativas" not in stage
    assert receipt_matches_dispatch(receipt, stage, "trace")
    assert not receipt_matches_dispatch({**receipt, "agent_mode": "geral"}, stage, "trace")
    assert compile_for_root(
        REPO_ROOT, workflow, profile, (), {"kind": "conceptual"}, previous_pipeline=pipeline,
    )["pipeline"]["selected_capability"] == pipeline["selected_capability"]


def test_fixed_stage_and_ambiguous_legacy_rules_reject_incompatible_capability(monkeypatch):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "tools/headless-governance-runner/src"))
    from governance_runner.routing.graph_policy import resolve_capability, select_stage_capability

    catalog = CATALOG["agents"]
    stages = [{"agent": "@code-review", "agent_mode": "geral", "nome": "gate"}]
    with pytest.raises(PermissionError, match="capability_mode_not_authorized"):
        select_stage_capability(stages, {"step_id": "gate", "agent": "code-review", "mode": "somente_estilo"}, catalog)
    with pytest.raises(ValueError, match="ambiguous"):
        resolve_capability(catalog, "docs-engineer", "business_rules")
    extraction_alias = next(alias for alias, mode in catalog["docs-engineer"]["aliases"].items()
                            if mode == "business_rules:extract")
    assert resolve_capability(catalog, extraction_alias) == ("docs-engineer", "business_rules:extract")
    assert resolve_capability(catalog, "docs-engineer", "business_rules", legacy_submode="extract") == (
        "docs-engineer", "business_rules:extract"
    )
    assert resolve_capability(catalog, "docs-engineer", "business_rules", legacy_submode="validate") == (
        "code-review", "business_rules:validate"
    )


def test_business_rules_validation_requires_structured_receipt_output(monkeypatch):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "tools/headless-governance-runner/src"))
    from governance_runner.routing.graph_policy import validate_business_rules_result, validate_step

    stage = {"n": 1, "agent": "@code-review", "step_id": "validation", "nome": "validation", "gate": "none",
             "output_contracts": {"@code-review": "business_rules_validation"}}
    pipeline = {"etapas": [stage]}
    required = "receipt_output_contract_unsatisfied"
    assert validate_step(REPO_ROOT, pipeline, {}, 1, "@code-review", {})["reasonCode"] == required
    sources = {"src/order.py": "class Order: pass\n"}
    row = {"rule_id": "BR-001", "verdict": "preserved", "category": "DOM", "evidence_refs": ["src/order.py:1"]}
    result = {"assessment": "validated", "verdict": "APROVADO", "rule_results": [row]}
    assert validate_business_rules_result(result, set(sources), sources.get, {"BR-001"})
    assert not validate_business_rules_result(result, set(sources), sources.get, {"BR-001", "BR-002"})
    assert not validate_business_rules_result({**result, "verdict": "APROVADO COM RESSALVAS"},
                                              set(sources), sources.get, {"BR-001"})
    for ref in ("../other.py:1", "src/order.py:15", "src/absent.py:1"):
        row["evidence_refs"] = [ref]
        assert not validate_business_rules_result(result, set(sources), sources.get, {"BR-001"})


def test_no_business_rules_requires_full_scoped_evidence(monkeypatch):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "tools/headless-governance-runner/src"))
    from governance_runner.routing.graph_policy import validate_business_rules_result

    sources = {"src/order.py": "# adapter only", "src/io.py": "# I/O only"}
    result = {"assessment": "no_rules", "verdict": "APROVADO", "rationale": "I/O adapters",
              "rule_results": [], "evidence_refs": ["src/order.py:1", "src/io.py:1"]}
    assert validate_business_rules_result(result, set(sources), sources.get, set())
    assert not validate_business_rules_result(result, set(sources), sources.get, {"BR-001"})
    assert not validate_business_rules_result({**result, "evidence_refs": ["src/order.py:1"]},
                                              set(sources), sources.get, set())


def test_materialized_plan_requires_existing_artifact_with_matching_type(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "tools/headless-governance-runner/src"))
    from governance_runner.routing.graph_policy import validate_output_contract

    stage = {"output_contracts": {"@docs-engineer": "materialized_plan"},
             "output_scope": {"plan_types": ["implementation"], "workflow": "WORKFLOW-REFACTORING",
                              "trace": "trace-plan", "allowed_files": ["src/*"]}}
    ref = "docs/plans/implementation/20261203-130000-example.md"
    artifact = tmp_path / ref
    delta = {"materialized_plan_ref": ref}
    assert not validate_output_contract(tmp_path, stage, "@docs-engineer", delta)
    artifact.parent.mkdir(parents=True)
    artifact.write_text("---\nstatus: DRAFT\napproved: false\nplan_type: feature\n---\n", encoding="utf-8")
    assert not validate_output_contract(tmp_path, stage, "@docs-engineer", delta)
    metadata = ("---\nstatus: DRAFT\napproved: false\nplan_type: implementation\nauthor: '@arch-advisor'\n"
                "workflow: WORKFLOW-REFACTORING\nworkflow_trace_id: trace-plan\nallowed_files: [src/test.py]\n---\n")
    # Use the legacy workflow field with the dispatch's trace enforced independently of the schema version.
    artifact.write_text(metadata.replace("workflow_trace_id: trace-plan\n", ""), encoding="utf-8")
    assert not validate_output_contract(tmp_path, stage, "@docs-engineer", delta)
    stage["output_scope"].pop("trace")
    assert validate_output_contract(tmp_path, stage, "@docs-engineer", delta)
    artifact.write_text(metadata.replace("workflow_trace_id: trace-plan\n", "")
                        .replace("src/test.py", "outside.py"), encoding="utf-8")
    assert not validate_output_contract(tmp_path, stage, "@docs-engineer", delta)



def test_required_skill_missing_or_invalid_blocks_before_dispatch(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "tools/headless-governance-runner/src"))
    from governance_runner.routing.graph_policy import mode_skills

    catalog = {"developer": {"required_skills": ["verification-before-completion"]}}
    with pytest.raises(PermissionError, match="capability_skill_unavailable"):
        mode_skills(tmp_path, catalog, "@developer", "default")
    path = tmp_path / ".github/skills/verification-before-completion/SKILL.md"
    path.parent.mkdir(parents=True)
    path.write_text("---\nname: verification-before-completion\n---\n", encoding="utf-8")
    with pytest.raises(PermissionError, match="capability_skill_invalid"):
        mode_skills(tmp_path, catalog, "@developer", "default")

def test_test_engineer_uses_stack_skills_only_for_matching_targets(monkeypatch):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "tools/headless-governance-runner/src"))
    from governance_runner.routing.graph_policy import mode_skills

    default = mode_skills(REPO_ROOT, CATALOG["agents"], "@test-engineer", "default")
    mixed = mode_skills(REPO_ROOT, CATALOG["agents"], "@test-engineer", "default",
                        target_files=["api/orders.py", "web/orders.tsx"])
    assert "test-coverage-governance" in default
    assert mixed == [*default, "test-implementation-backend", "test-implementation-frontend"]
