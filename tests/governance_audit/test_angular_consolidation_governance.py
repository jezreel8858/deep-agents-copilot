from tests.governance_audit._helpers import read_stack_context


def test_capacidades_de_entrega_por_papel():
    context = read_stack_context("angular")
    assert context["adapters"] == ['angular-v21-frontend.instructions.md']
    assert set(context["skills"]) == {"arch-advisor", "developer", "test-engineer"}
    assert {'angular-frontend-patterns', 'figma-design-to-code-patterns'} <= set(context["skills"]["arch-advisor"])
    assert {'frontend-componentization-patterns', 'angular-implementation-patterns', 'design-system-component-contracts'} <= set(context["skills"]["developer"])
    assert {'frontend-visual-feedback-loop', 'test-implementation-frontend'} <= set(context["skills"]["test-engineer"])
    assert context["ordem_testes"] == "test-last"
