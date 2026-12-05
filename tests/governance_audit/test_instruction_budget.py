"""Guardrails deterministicos de orcamento de instrucoes (Instruction Budget).

Garante que arquivos sempre carregados no contexto do modelo (copilot-instructions,
agent-root, especialistas e SKILL.md) respeitem
tetos rigidos de linhas e nao dupliquem schemas YAML ja centralizados em SSOT (R-003).
"""

from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
COPILOT_INSTRUCTIONS = REPO_ROOT / ".github" / "copilot-instructions.md"
AGENTS_DIR = REPO_ROOT / ".github" / "agents"
SKILLS_DIR = REPO_ROOT / ".github" / "skills"
SCHEMA_REF = ".github/skills/agent-contracts/references/receipt-step-delta-schema.yaml"

MAX_COPILOT_INSTRUCTIONS_LINES = 160
MAX_ROUTER_AGENT_LINES = 550
MAX_SPECIALIST_AGENT_LINES = 460
MAX_SKILL_LINES = 300


def _line_count(path: Path) -> int:
    return len(path.read_text(encoding="utf-8").splitlines())


def test_copilot_instructions_within_budget() -> None:
    assert COPILOT_INSTRUCTIONS.exists(), "copilot-instructions.md nao encontrado"
    lines = _line_count(COPILOT_INSTRUCTIONS)
    assert lines <= MAX_COPILOT_INSTRUCTIONS_LINES, (
        f".github/copilot-instructions.md excedeu o teto ({lines} > {MAX_COPILOT_INSTRUCTIONS_LINES} linhas)"
    )


def test_execution_guidance_and_receipt_contract_have_canonical_sources() -> None:
    contexts = (SKILLS_DIR / "context-mode/SKILL.md").read_text(encoding="utf-8")
    contracts = (SKILLS_DIR / "agent-contracts/SKILL.md").read_text(encoding="utf-8")
    for marker in ("R-059", "R-060", "5 tool turns", "4º turno", "Máx. 1 Retry"):
        assert marker in contexts
    for marker in ("R-068", "profile_note", "risk_evidence", "plan_conformance", "allowed_files",
                   "references/receipt-step-delta-schema.yaml"):
        assert marker in contracts
    assert (REPO_ROOT / SCHEMA_REF).is_file()


@pytest.mark.parametrize(
    "agent_file",
    sorted(AGENTS_DIR.rglob("*.agent.md")),
    ids=lambda p: p.relative_to(AGENTS_DIR).as_posix(),
)
def test_agent_files_within_instruction_budget(agent_file: Path) -> None:
    content = agent_file.read_text(encoding="utf-8")
    lines = len(content.splitlines())
    is_router_or_root = (
            agent_file.name == "agent-root.agent.md"
            or agent_file.name.endswith("-router.agent.md")
    )
    limit = MAX_ROUTER_AGENT_LINES if is_router_or_root else MAX_SPECIALIST_AGENT_LINES
    assert lines <= limit, (
        f"{agent_file.relative_to(AGENTS_DIR)} excedeu o orcamento de instrucoes ({lines} > {limit} linhas)"
    )
    assert "exports_and_signatures:" not in content, (
        f"{agent_file.name} contem exemplo YAML inline de step_delta; referencie {SCHEMA_REF}"
    )


@pytest.mark.parametrize(
    "skill_file",
    sorted(SKILLS_DIR.glob("*/SKILL.md")),
    ids=lambda p: p.parent.name,
)
def test_skill_files_respect_progressive_disclosure_budget(skill_file: Path) -> None:
    lines = _line_count(skill_file)
    assert lines <= MAX_SKILL_LINES, (
        f"{skill_file.relative_to(REPO_ROOT)} excedeu o teto de SKILL.md ({lines} > {MAX_SKILL_LINES} linhas)"
    )


RECEIPT_CLAUSE = "Se o despacho incluir molde de recibo"
PROMPTS_DIR = REPO_ROOT / ".github" / "prompts"


def test_recibo_nao_duplica_o_schema_nas_instrucoes() -> None:
    content = (SKILLS_DIR / "agent-contracts/SKILL.md").read_text(encoding="utf-8")
    receipt = content.split("## Recibo de etapa (R-068)", 1)[1].split("\n## ", 1)[0]
    assert "receipt-step-delta-schema.yaml" in receipt
    assert "receipt_id:" not in receipt
    assert "Sem molde" in receipt


def _frontmatter(path: Path) -> dict:
    import yaml

    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    return yaml.safe_load(text.split("---", 2)[1]) or {}


def test_clausula_de_recibo_so_em_artefatos_de_pipeline() -> None:
    for agent in sorted(AGENTS_DIR.glob("*.agent.md")):
        content = agent.read_text(encoding="utf-8")
        exempt = agent.stem in {"agent-router.agent", "agent-root.agent"}
        assert (RECEIPT_CLAUSE in content) is not exempt, agent.name
    for prompt in sorted(PROMPTS_DIR.glob("*.prompt.md")):
        content = prompt.read_text(encoding="utf-8")
        exempt = prompt.name == "agent-router.prompt.md" or _frontmatter(prompt).get("router_bypass") == "utility"
        assert (RECEIPT_CLAUSE in content) is not exempt, prompt.name


def test_coerencia_fontes_contrato_recibo() -> None:
    skill = (SKILLS_DIR / "agent-contracts/SKILL.md").read_text(encoding="utf-8")
    perfis = (SKILLS_DIR / "handoff-governance/references/perfis-execucao-ide.md").read_text(encoding="utf-8")
    root = (AGENTS_DIR / "agent-root.agent.md").read_text(encoding="utf-8")

    assert "Sem molde, o fluxo é externo ao pipeline" not in skill
    assert "step_delta.notes_for_next_step" in skill
    assert "receipt_yaml" in perfis
    assert "não delegue" in perfis
    assert "dispatch_query: true" in root
    assert "receipt_yaml" in root
    assert "não delegue" in root

