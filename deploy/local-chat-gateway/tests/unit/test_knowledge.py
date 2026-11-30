from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from local_chat_gateway.knowledge import retrieve
from local_chat_gateway.knowledge_refresh import refresh
from test_knowledge_refresh import commit, create_repo, fake_graph


def test_context_mode_candidates_are_reread_from_registered_commit(tmp_path: Path):
    project = create_repo(tmp_path / "project")
    root, cache = Path(project.path_container), tmp_path / "cache"
    (root / "docs").mkdir()
    doc = root / "docs" / "material.md"
    doc.write_text("knowledge_category: known_antipattern\nretry_policy veio do commit.\n", encoding="utf-8")
    head = commit(root, "document")
    refresh(cache, project, run_graph=fake_graph)
    doc.write_text("retry_policy apareceu apenas na árvore local.\n", encoding="utf-8")
    other = create_repo(tmp_path / "other", project.id)

    def query(scope, terms, timeout):
        assert scope == root and "retry_policy" in terms and timeout > 0
        return ["../other/origem antiga.py", str(other.path_container) + "/origem antiga.py",
                ".env", "docs/material.md"]

    context = retrieve(cache, project, "retry_policy", use_codegraph=False, context_search=query, timeout=12)
    (record,) = context.records
    assert record.source == "context-mode" and record.commit == head
    assert record.path == "docs/material.md" and record.category == "known_antipattern"
    assert "veio do commit" in record.content
    assert ("context-mode", "unverified") in context.omissions
    assert not retrieve(cache, other, "retry_policy").records


def test_verified_symbol_and_rejection_of_wrong_hash(tmp_path: Path):
    project = create_repo(tmp_path / "repo")
    root, cache = Path(project.path_container), tmp_path / "cache"
    refresh(cache, project, run_graph=fake_graph)
    committed = subprocess.check_output(
        ["git", "cat-file", "blob", "HEAD:origem antiga.py"], cwd=root
    )
    digest = hashlib.sha256(committed).hexdigest()

    def query(_folder, *_args, **_kwargs):
        return json.dumps({"results": [{
            "file": "origem antiga.py", "name": "exemplo_fase_e",
            "line": 1, "endLine": 2, "fileHash": digest,
        }]}).encode()

    (record,) = retrieve(cache, project, "exemplo_fase_e", use_context_mode=False, run_graph=query, timeout=12).records
    assert record.source == "codegraph" and record.first_line == 1 and record.last_line == 2
    assert record.validation_status == "verified"
    digest = "incorrect"
    outdated = retrieve(cache, project, "exemplo_fase_e", use_context_mode=False, run_graph=query, timeout=12)
    assert not outdated.records
    assert ("codegraph", "unverified") in outdated.omissions


def test_new_head_omits_old_records_until_refresh(tmp_path: Path):
    project = create_repo(tmp_path / "repo")
    root, cache = Path(project.path_container), tmp_path / "cache"
    (root / "README.md").write_text("evidencia_fase_e\n", encoding="utf-8")
    commit(root, "doc")
    refresh(cache, project, run_graph=fake_graph)
    assert retrieve(cache, project, "evidencia_fase_e", use_codegraph=False, use_context_mode=False, timeout=12).records
    (root / "README.md").unlink()
    commit(root, "remove documentation")
    stale = retrieve(cache, project, "evidencia_fase_e", use_codegraph=False, use_context_mode=False, timeout=12)
    assert not stale.records and stale.omissions == (("knowledge", "stale"),)
    refresh(cache, project, run_graph=fake_graph)
    assert not retrieve(cache, project, "evidencia_fase_e", use_codegraph=False, use_context_mode=False, timeout=12).records


def test_context_mode_stdio_returns_only_source_candidates(tmp_path: Path, monkeypatch):
    import sys
    from local_chat_gateway.knowledge import _context_mode

    (tmp_path / "server").write_text(
        "import json, sys\n"
        "for line in sys.stdin:\n"
        "    req = json.loads(line)\n"
        "    if req.get('id') == 1:\n"
        "        resp = {'id': 1, 'result': {'protocolVersion': '2024-11-05'}}\n"
        "    elif req.get('id') == 2:\n"
        "        args = req['params']['arguments']\n"
        "        assert args['scope'] == 'worktree' and args['queries'] == ['retry_policy']\n"
        "        resp = {'id': 2, 'result': {'content': [{'type': 'text', 'text': "
        "'docs/rules.md #1: evidência\\nctx_execute: x #4: sem origem'}]}}\n"
        "    else:\n"
        "        continue\n"
        "    print(json.dumps(resp), flush=True)\n",
        encoding="utf-8",
    )
    monkeypatch.setattr("local_chat_gateway.knowledge.shutil.which", lambda _name: sys.executable)
    assert _context_mode(tmp_path, ("retry_policy",), 8) == ["docs/rules.md"]


def test_context_mode_warms_by_project_and_revision_without_blocking(tmp_path: Path, monkeypatch):
    import threading
    import time
    from local_chat_gateway import knowledge

    release = threading.Event()
    seen = []

    def search(root, terms, timeout):
        seen.append((root, terms))
        release.wait(timeout=2)
        return ["docs/verified.md"]

    monkeypatch.setattr(knowledge, "_context_mode", search)
    try:
        assert knowledge._context_paths(tmp_path, "a" * 40, ("retry",), time.monotonic() + 1) is None
    finally:
        release.set()
    key = (tmp_path, "a" * 40, ("retry",))
    knowledge._CONTEXT_JOBS[key][1].result(timeout=5)
    assert knowledge._context_paths(tmp_path, "a" * 40, ("retry",), time.monotonic() + 1) == [
        "docs/verified.md"
    ]
    assert seen == [(tmp_path, ("retry",))]
