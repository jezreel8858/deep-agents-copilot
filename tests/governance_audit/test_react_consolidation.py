from tests.governance_audit._helpers import read_stack_context


def test_capacidades_de_entrega_por_papel():
    context = read_stack_context("react")
    assert context["adapters"] == ['react-frontend.instructions.md']
    assert set(context["skills"]) == {"arch-advisor", "developer", "test-engineer"}
    assert {'react-performance-patterns', 'react-frontend-patterns'} <= set(context["skills"]["arch-advisor"])
    assert {'react-implementation-patterns', 'react-responsive-ui-patterns'} <= set(context["skills"]["developer"])
    assert {'test-implementation-frontend', 'test-implementation-react-vitest'} <= set(context["skills"]["test-engineer"])
    assert context["ordem_testes"] == "test-last"
