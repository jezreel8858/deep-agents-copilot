from tests.governance_audit._helpers import read_stack_context


def test_capacidades_de_entrega_por_papel():
    context = read_stack_context("python")
    assert context["adapters"] == ['python-backend.instructions.md']
    assert set(context["skills"]) == {"arch-advisor", "developer", "test-engineer"}
    assert {'performance-engineering-patterns', 'embedded-runtime-governance'} <= set(context["skills"]["arch-advisor"])
    assert {'performance-engineering-patterns', 'embedded-runtime-governance'} <= set(context["skills"]["developer"])
    assert {'test-coverage-governance', 'test-implementation-backend'} <= set(context["skills"]["test-engineer"])
