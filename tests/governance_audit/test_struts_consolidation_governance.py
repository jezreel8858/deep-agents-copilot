from tests.governance_audit._helpers import read_stack_context


def test_capacidades_de_entrega_por_papel():
    context = read_stack_context("struts")
    assert context["adapters"] == []
    assert set(context["skills"]) == {"arch-advisor", "developer", "test-engineer"}
    assert {'java-jdk-backend-governance', 'security-review-patterns'} <= set(context["skills"]["arch-advisor"])
    assert {'performance-engineering-patterns', 'java-jdk-backend-governance'} <= set(context["skills"]["developer"])
    assert {'test-implementation-backend', 'test-coverage-governance'} <= set(context["skills"]["test-engineer"])
