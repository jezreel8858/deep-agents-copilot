"""As receitas por stack continuam carregáveis após a consolidação."""
from pathlib import Path
import re

import pytest

SKILLS = Path(__file__).resolve().parents[2] / ".github/skills"
RECIPES = [
    ("test-implementation-backend", "python-pytest.md"),
    ("test-implementation-backend", "spring-boot-junit.md"),
    ("test-implementation-frontend", "angular-jasmine.md"),
    ("test-implementation-frontend", "angular-vitest.md"),
    ("test-implementation-frontend", "react-vitest.md"),
    ("angular-frontend-patterns", "performance.md"),
    ("react-frontend-patterns", "performance.md"),
    ("spring-boot-backend-patterns", "performance.md"),
    ("spring-reactive-webflux-patterns", "performance.md"),
]


@pytest.mark.parametrize(("skill", "name"), RECIPES)
def test_stack_recipe_is_discoverable_from_parent_and_bounded(skill, name):
    parent = SKILLS / skill
    source = (parent / "SKILL.md").read_text(encoding="utf-8")
    recipe = parent / "references" / name
    text = recipe.read_text(encoding="utf-8")
    assert f"](references/{name})" in source
    assert len(text.splitlines()) <= 500
    assert not text.startswith("---")

    for link in re.findall(r"\]\(([^\s()#<>]+)(?:#[^\s()]*)?\)", text):
        if link.startswith(("http:", "https:", "mailto:", "/")):
            continue
        if "SKILL.md" in link or "references/" in link or link.endswith("patterns-and-examples.md"):
            target = SKILLS.parents[1] / link if link.startswith(".github/") else recipe.parent / link
            assert target.is_file(), (recipe, link)
