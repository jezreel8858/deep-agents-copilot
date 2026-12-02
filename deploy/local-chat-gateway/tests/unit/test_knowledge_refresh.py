from __future__ import annotations

import shutil
import sqlite3
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path

import pytest

from local_chat_gateway.knowledge_refresh import (
    KnowledgeRefreshError, codegraph, generation_path, git_changes, load_publication,
    project_index, refresh, rollback,
)
from local_chat_gateway.projects_catalog import ProjetoRegistrado


def git_command(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def commit(root: Path, message: str) -> str:
    git_command(root, "add", "-A")
    git_command(
        root, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", message,
    )
    return git_command(root, "rev-parse", "HEAD")


def create_repo(path: Path, project_id: str = "fixture") -> ProjetoRegistrado:
    path.mkdir()
    git_command(path, "init", "-qb", "main")
    (path / "origem antiga.py").write_text("def exemplo_fase_e():\n    return 17\n", encoding="utf-8")
    (path / "excluir.py").write_text("valor = 2\n", encoding="utf-8")
    (path / ".env").write_text("FIXTURE=excluded\n", encoding="utf-8")
    commit(path, "initial")
    return ProjetoRegistrado(project_id, project_id, str(path))


def fake_graph(folder: Path, *args: str, timeout: float = 4) -> bytes:
    if args[0] != "build":
        return b'{"results":[]}'
    assert not (folder / "source" / ".env").exists()
    with closing(sqlite3.connect(folder / "graph.db")) as conn:
        for table in ("nodes", "edges", "file_hashes"):
            conn.execute(f"CREATE TABLE IF NOT EXISTS {table} (id INTEGER)")
        conn.commit()
    return b""


def test_git_delta_and_incremental_refresh_preserve_checkout(tmp_path: Path):
    project = create_repo(tmp_path / "repo")
    root = Path(project.path_container)
    cache = tmp_path / "cache"
    initial = refresh(cache, project, run_graph=fake_graph)
    assert initial.strategy == "full"
    assert refresh(cache, project, run_graph=lambda *_: pytest.fail("reindexed")).strategy == "unchanged"
    git_command(root, "mv", "origem antiga.py", "destino novo.py")
    (root / "excluir.py").unlink()
    (root / "novo.py").write_text("valor = 4\n", encoding="utf-8")
    head = commit(root, "delta")
    (root / "local.txt").write_text("working tree only", encoding="utf-8")
    assert {(d.status, d.path, d.old_path) for d in git_changes(root, initial.commit, head)} == {
        ("D", "excluir.py", None),
        ("R", "destino novo.py", "origem antiga.py"),
        ("A", "novo.py", None),
    }
    updated = refresh(cache, project, run_graph=fake_graph)
    assert (updated.strategy, updated.changed, updated.removed, updated.renamed) == ("incremental", 1, 1, 1)
    assert git_command(root, "branch", "--show-current") == "main"
    assert git_command(root, "status", "--porcelain") == "?? local.txt"
    assert rollback(cache, project).commit == initial.commit


def test_git_branch_change_and_divergence_use_full_refresh(tmp_path: Path):
    project = create_repo(tmp_path / "repo")
    root, cache = Path(project.path_container), tmp_path / "cache"
    initial = refresh(cache, project, run_graph=fake_graph)
    git_command(root, "branch", "alternative")
    (root / "main.py").write_text("main = True\n", encoding="utf-8")
    commit(root, "main branch")
    assert refresh(cache, project, run_graph=fake_graph).strategy == "incremental"
    git_command(root, "switch", "-q", "alternative")
    (root / "alt.py").write_text("alt = True\n", encoding="utf-8")
    alternate = commit(root, "alternative branch")
    assert alternate != initial.commit
    assert refresh(cache, replace(project, branch="alternative"), run_graph=fake_graph).strategy == "full"
    git_command(root, "switch", "--detach", initial.commit)
    (root / "another.py").write_text("other = True\n", encoding="utf-8")
    diverged = commit(root, "diverged ref")
    git_command(root, "update-ref", "refs/heads/alternative", diverged, alternate)
    assert refresh(cache, replace(project, branch="alternative"), run_graph=fake_graph).strategy == "full"


def test_failure_preserves_publication_and_next_run_recovers(tmp_path: Path):
    project = create_repo(tmp_path / "repo")
    root, cache = Path(project.path_container), tmp_path / "cache"
    refresh(cache, project, run_graph=fake_graph)
    index = project_index(cache, project)
    before = load_publication(index)
    (root / "added.py").write_text("a = 1\n", encoding="utf-8")
    commit(root, "delta")

    def fail_build(folder, *args, **kwargs):
        if args[0] == "build":
            raise KnowledgeRefreshError("simulated_failure")
        return b"{}"

    with pytest.raises(KnowledgeRefreshError, match="simulated_failure"):
        refresh(cache, project, run_graph=fail_build)
    assert load_publication(index) == before
    assert refresh(cache, project, run_graph=fake_graph).strategy == "incremental"


def test_publication_compares_expected_generation_between_writers(tmp_path: Path):
    project = create_repo(tmp_path / "repo")
    cache = tmp_path / "cache"
    ready = threading.Barrier(2)

    def simultaneous(folder, *args, **kwargs):
        result = fake_graph(folder, *args, **kwargs)
        ready.wait(timeout=10)
        return result

    def worker():
        try:
            return refresh(cache, project, run_graph=simultaneous).strategy
        except KnowledgeRefreshError as exc:
            return str(exc)

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: worker(), range(2))) == ["full", "publication_changed"]
    publication = load_publication(project_index(cache, project))
    assert publication is not None and publication.previous is None


def test_reject_cache_inside_checkout(tmp_path: Path):
    project = create_repo(tmp_path / "repo")
    with pytest.raises(KnowledgeRefreshError, match="cache_inside_project_checkout"):
        refresh(Path(project.path_container) / "cache", project, run_graph=fake_graph)


@pytest.mark.skipif(not shutil.which("codegraph"), reason="Native CodeGraph executable not installed")
def test_native_codegraph_incremental_renamed_symbol(tmp_path: Path):
    project = create_repo(tmp_path / "repo")
    root, cache = Path(project.path_container), tmp_path / "cache"
    assert refresh(cache, project).strategy == "full"
    git_command(root, "mv", "origem antiga.py", "destino novo.py")
    commit(root, "rename")
    assert refresh(cache, project).strategy == "incremental"
    index = project_index(cache, project)
    published = load_publication(index)
    assert published is not None and published.previous is not None
    output = codegraph(generation_path(index, published.current), "query", "exemplo_fase_e",
                       "--db", "graph.db", "--json", timeout=30)
    assert b"destino novo.py" in output and b"origem antiga.py" not in output
