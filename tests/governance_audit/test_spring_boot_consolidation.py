from tests.governance_audit._helpers import read_stack_context


def test_capacidades_de_entrega_por_papel():
    context = read_stack_context("spring-boot")
    assert context["adapters"] == ['spring-boot-backend.instructions.md']
    assert set(context["skills"]) == {"arch-advisor", "developer", "test-engineer"}
    assert {'spring-boot-backend-patterns'} <= set(context["skills"]["arch-advisor"])
    assert {'spring-boot-performance-patterns', 'embedded-runtime-governance', 'spring-boot-implementation-patterns'} <= set(context["skills"]["developer"])
    assert {'embedded-runtime-governance', 'test-implementation-spring-boot'} <= set(context["skills"]["test-engineer"])
