from tests.governance_audit._helpers import read_stack_context


def test_capacidades_de_entrega_por_papel():
    context = read_stack_context("spring-reactive")
    assert context["adapters"] == ['spring-boot-backend.instructions.md']
    assert set(context["skills"]) == {"arch-advisor", "developer", "test-engineer"}
    assert {'spring-reactive-webflux-patterns'} <= set(context["skills"]["arch-advisor"])
    assert {'spring-reactive-webflux-patterns', 'spring-reactive-implementation-patterns'} <= set(context["skills"]["developer"])
    assert {'test-coverage-governance', 'spring-reactive-implementation-patterns'} <= set(context["skills"]["test-engineer"])


def test_skill_reativa_preserva_verificacao_de_event_loop_e_stepverifier():
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    skill = root / ".github/skills/spring-reactive-implementation-patterns/SKILL.md"
    text = skill.read_text(encoding="utf-8").lower()
    assert "event loop" in text or "event-loop" in text
    assert "stepverifier" in text
