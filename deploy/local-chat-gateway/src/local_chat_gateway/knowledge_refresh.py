"""Build and publish a project-scoped CodeGraph generation from local Git."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import logging
import os
import re
import shutil
import sqlite3
import subprocess
import tarfile
import tempfile
import time
import uuid
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath

from local_chat_gateway.projects_catalog import ProjetoRegistrado, carregar_projetos

logger = logging.getLogger(__name__)
_SHA = re.compile(r"[a-f0-9]{40}(?:[a-f0-9]{24})?")
_GENERATION = re.compile(r"[a-f0-9]{32}")
_CLI_ARG = re.compile(r"[A-Za-z0-9_./ -]+")
_GRAPH_FORMAT = 1
_BLOCKED = frozenset({".git", ".codegraph", ".codex", ".aws", ".ssh", "secrets"})
_BLOCKED_SUFFIXES = frozenset({".pem", ".key", ".p12", ".pfx", ".kdbx"})
_GIT_ENV = {name: value for name, value in os.environ.items() if not name.upper().startswith("GIT_")}


class KnowledgeRefreshError(RuntimeError):
    """A checked input, provider or publication prerequisite failed."""


@dataclass(frozen=True)
class Revision:
    branch: str
    commit: str
    generation: str


@dataclass(frozen=True)
class Publication:
    current: Revision
    previous: Revision | None = None


@dataclass(frozen=True)
class GitChange:
    status: str
    path: str
    old_path: str | None = None


@dataclass(frozen=True)
class RefreshResult:
    strategy: str
    commit: str
    changed: int = 0
    removed: int = 0
    renamed: int = 0
    impacted: int = 0
    reason: str = ""


def project_index(cache: Path, project: ProjetoRegistrado) -> Path:
    root = Path(project.path_container).resolve()
    key = hashlib.sha256(f"{project.id}\0{os.path.normcase(str(root))}".encode()).hexdigest()
    index = cache / key
    if index.is_symlink() or not index.resolve().is_relative_to(cache.resolve()):
        raise KnowledgeRefreshError("project_index_outside_cache")
    return index


def permitted_path(value: str) -> bool:
    path = PurePosixPath(value)
    if path.is_absolute() or value != path.as_posix() or "\\" in value or ":" in value:
        return False
    if not path.parts or any(
        part in {".", ".."}
        or part.casefold() in _BLOCKED
        or part.casefold().startswith(".env")
        or part.endswith((" ", "."))
        or any(ord(ch) < 32 or ch in '<>"|?*' for ch in part)
        or PurePosixPath(part).stem.casefold() in {
            "con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)),
            *(f"lpt{i}" for i in range(1, 10)),
        }
        for part in path.parts
    ):
        return False
    return path.suffix.casefold() not in _BLOCKED_SUFFIXES


def _run(args: list[str], cwd: Path, *, timeout: float, env=None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            args, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=timeout, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise KnowledgeRefreshError("command_unavailable_or_timeout") from exc


def git(
    root: Path, *args: str, timeout: float = 15, allow_no_matches: bool = False
) -> bytes:
    result = _run(["git", *args], root, timeout=timeout, env=_GIT_ENV)
    if allow_no_matches and result.returncode == 1:
        return b""
    if result.returncode:
        raise KnowledgeRefreshError("git_command_failed")
    return result.stdout


def project_revision(
    project: ProjetoRegistrado, *, timeout: float = 12
) -> tuple[Path, str, str]:
    root = Path(project.path_container).resolve()
    deadline = time.monotonic() + timeout

    def read(*args: str) -> bytes:
        left = deadline - time.monotonic()
        if left <= 0:
            raise KnowledgeRefreshError("revision_lookup_timeout")
        return git(root, *args, timeout=min(3, left))

    branch = project.branch
    if branch is None:
        info = read(
            "rev-parse", "--show-toplevel", "HEAD", "--symbolic-full-name", "HEAD"
        ).decode().splitlines()
        if len(info) != 3 or not info[2].startswith("refs/heads/"):
            raise KnowledgeRefreshError("branch_required_for_detached_head")
        top, revision, ref = info
        branch = ref.removeprefix("refs/heads/")
    else:
        ref = f"refs/heads/{branch}"
        read("check-ref-format", ref)
        info = read("rev-parse", "--show-toplevel", f"{ref}^{{commit}}").decode().splitlines()
        if len(info) != 2:
            raise KnowledgeRefreshError("invalid_configured_branch")
        top, revision = info
    if Path(top).resolve() != root:
        raise KnowledgeRefreshError("project_root_is_not_repository_root")
    if not _SHA.fullmatch(revision):
        raise KnowledgeRefreshError("invalid_commit")
    return root, branch, revision


def git_changes(root: Path, base: str, target: str) -> tuple[GitChange, ...]:
    fields = git(root, "diff", "--name-status", "-z", "--find-renames", base, target, "--").split(b"\0")
    if fields[-1] != b"":
        raise KnowledgeRefreshError("invalid_git_delta")
    result = []
    i = 0
    while i < len(fields) - 1:
        status = fields[i].decode("ascii")[:1]
        count = 3 if status in {"R", "C"} else 2
        if not status or i + count >= len(fields):
            raise KnowledgeRefreshError("invalid_git_delta")
        paths = [item.decode("utf-8", "surrogateescape") for item in fields[i + 1:i + count]]
        result.append(GitChange(status, paths[-1], paths[0] if count == 3 else None))
        i += count
    return tuple(result)


def _revision(values: object) -> Revision:
    if not isinstance(values, dict) or set(values) != {"branch", "commit", "generation"}:
        raise KnowledgeRefreshError("invalid_publication")
    branch, commit, generation = (values[k] for k in ("branch", "commit", "generation"))
    if not (
        isinstance(branch, str) and branch and isinstance(commit, str) and _SHA.fullmatch(commit)
        and isinstance(generation, str) and _GENERATION.fullmatch(generation)
    ):
        raise KnowledgeRefreshError("invalid_publication")
    return Revision(branch, commit, generation)


def load_publication(index: Path) -> Publication | None:
    try:
        path = index / "publication.json"
        if path.is_symlink():
            raise KnowledgeRefreshError("invalid_publication")
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as exc:
        raise KnowledgeRefreshError("invalid_publication") from exc
    if not isinstance(data, dict) or data.get("format") != _GRAPH_FORMAT:
        raise KnowledgeRefreshError("invalid_publication")
    previous = data.get("previous")
    return Publication(_revision(data.get("current")), _revision(previous) if previous else None)


def generation_path(index: Path, revision: Revision) -> Path:
    path = index / revision.generation
    if path.is_symlink() or not path.resolve().is_relative_to(index.resolve()):
        raise KnowledgeRefreshError("generation_outside_project_index")
    return path


def codegraph(cwd: Path, *args: str, timeout: float = 4) -> bytes:
    # On Windows the installed npm executable can be a batch shim.
    if any(not _CLI_ARG.fullmatch(arg) for arg in args):
        raise KnowledgeRefreshError("invalid_codegraph_argument")
    executable = shutil.which("codegraph")
    if not executable:
        raise KnowledgeRefreshError("codegraph_unavailable")
    result = _run([executable, *args], cwd, timeout=timeout)
    if result.returncode:
        raise KnowledgeRefreshError("codegraph_command_failed")
    return result.stdout


def _win_long_path(path: Path) -> Path:
    if os.name == "nt":
        resolved = str(path.resolve())
        if not resolved.startswith("\\\\?\\"):
            if resolved.startswith("\\\\"):
                return Path("\\\\?\\UNC\\" + resolved[2:])
            return Path("\\\\?\\" + resolved)
    return path


def snapshot_source(
    root: Path, commit: str, stage: Path, *, permit: Callable[[str], bool] = permitted_path,
    filter_blob: Callable[[bytes], bool] | None = None,
) -> Path:
    source = stage / "source"
    source.mkdir()
    tar_bytes = git(root, "archive", "--format=tar", commit, timeout=90)
    created_dirs: set[Path] = set()
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as archive:
        for entry in archive:
            if not entry.isfile() or not permit(entry.name):
                continue
            if filter_blob is None:
                destination = _win_long_path(source.joinpath(*PurePosixPath(entry.name).parts))
                parent = destination.parent
                if parent not in created_dirs:
                    parent.mkdir(parents=True, exist_ok=True)
                    created_dirs.add(parent)
                blob = archive.extractfile(entry)
                if blob is None:
                    raise KnowledgeRefreshError("invalid_archive")
                with blob, destination.open("xb") as output:
                    shutil.copyfileobj(blob, output)
            else:
                blob = archive.extractfile(entry)
                if blob is None:
                    raise KnowledgeRefreshError("invalid_archive")
                with blob:
                    content = blob.read(2_097_153)
                if filter_blob(content):
                    destination = _win_long_path(source.joinpath(*PurePosixPath(entry.name).parts))
                    parent = destination.parent
                    if parent not in created_dirs:
                        parent.mkdir(parents=True, exist_ok=True)
                        created_dirs.add(parent)
                    destination.write_bytes(content)
    return source


def _validate_index(path: Path) -> None:
    if path.is_symlink() or not path.is_file():
        raise KnowledgeRefreshError("index_not_created")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as conn:
        if conn.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise KnowledgeRefreshError("index_failed_validation")
        tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master")}
        if not {"nodes", "edges", "file_hashes"} <= tables:
            raise KnowledgeRefreshError("unsupported_codegraph_schema")


def _backup_index(active: Path, staged: Path) -> None:
    with closing(sqlite3.connect(active.as_uri() + "?mode=ro", uri=True)) as old:
        with closing(sqlite3.connect(staged)) as new:
            old.backup(new)


@contextmanager
def _publication_lock(index: Path) -> Iterator[None]:
    with (index / "publication.lock").open("a+b") as handle:
        if handle.tell() == 0:
            handle.write(b"\0")
            handle.flush()
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle, fcntl.LOCK_UN)


def _publish(index: Path, publication: Publication) -> None:
    pending = index / f".{uuid.uuid4().hex}.json"
    try:
        with pending.open("x", encoding="utf-8") as stream:
            json.dump({"format": _GRAPH_FORMAT, **asdict(publication)}, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(pending, index / "publication.json")
    finally:
        pending.unlink(missing_ok=True)


def _impact(active: Path, delta: tuple[GitChange, ...], run_graph: Callable[..., bytes]) -> int:
    files = dict.fromkeys(change.old_path or change.path for change in delta if change.status != "A")
    impacted = 0
    for path in list(files)[:12]:
        if not permitted_path(path) or path.startswith("-") or not _CLI_ARG.fullmatch(path):
            continue
        try:
            data = json.loads(run_graph(active, "impact", path, "--db", "graph.db", "--json"))
        except (KnowledgeRefreshError, ValueError):
            continue
        if data:
            impacted += 1
    return impacted


def refresh(
    cache: Path, project: ProjetoRegistrado, *, run_graph: Callable[..., bytes] = codegraph,
    permit: Callable[[str], bool] = permitted_path, validate_existing: bool = False,
    filter_blob: Callable[[bytes], bool] | None = None,
) -> RefreshResult:
    root, branch, commit = project_revision(project)
    if cache.resolve().is_relative_to(root):
        raise KnowledgeRefreshError("cache_inside_project_checkout")
    index = project_index(cache.resolve(), project)
    index.mkdir(parents=True, exist_ok=True)
    baseline = load_publication(index)
    previous = baseline.current if baseline is not None else None
    active = generation_path(index, previous) if previous is not None else None
    if previous and previous.branch == branch and previous.commit == commit and active:
        if (active / "graph.db").is_file():
            try:
                if validate_existing:
                    _validate_index(active / "graph.db")
                return RefreshResult("unchanged", commit, reason="same_commit")
            except (KnowledgeRefreshError, sqlite3.DatabaseError):
                active = None
    ancestor_check = (
        _run(["git", "merge-base", "--is-ancestor", previous.commit, commit], root,
             timeout=15, env=_GIT_ENV)
        if previous and previous.branch == branch else None
    )
    incremental = bool(
        ancestor_check and ancestor_check.returncode == 0 and active and (active / "graph.db").is_file()
    )
    delta = git_changes(root, previous.commit, commit) if incremental and previous else ()
    strategy, reason = "full", "first_publication"
    if incremental:
        strategy, reason = "incremental", "ancestor_revision"
    elif previous is not None:
        if previous.branch != branch:
            reason = "branch_changed"
        elif ancestor_check and ancestor_check.returncode != 0:
            reason = "history_diverged_or_missing"
        else:
            reason = "index_unavailable"
    impacted = _impact(active, delta, run_graph) if incremental and active else 0

    with tempfile.TemporaryDirectory(prefix="cg-", ignore_cleanup_errors=True) as directory:
        stage = Path(directory)
        source = snapshot_source(root, commit, stage, permit=permit, filter_blob=filter_blob)
        if incremental and active:
            _backup_index(active / "graph.db", stage / "graph.db")
        args = ["build", source.name, "--db", "graph.db"]
        if not incremental:
            args.append("--no-incremental")
        run_graph(stage, *args, timeout=120)
        _validate_index(stage / "graph.db")
        with closing(sqlite3.connect(stage / "graph.db")) as conn:
            if conn.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0] != 0:
                raise KnowledgeRefreshError("index_checkpoint_busy")

        with _publication_lock(index):
            if load_publication(index) != baseline or project_revision(project)[1:] != (branch, commit):
                raise KnowledgeRefreshError("publication_changed")
            revision = Revision(branch, commit, uuid.uuid4().hex)
            generation = generation_path(index, revision)
            generation.mkdir()
            staged_db = index / f".graph-{revision.generation}.tmp"
            try:
                shutil.copy2(stage / "graph.db", staged_db)
                os.replace(staged_db, generation / "graph.db")
            except BaseException:
                staged_db.unlink(missing_ok=True)
                raise
            try:
                _publish(index, Publication(revision, previous))
            except BaseException:
                (generation / "graph.db").unlink(missing_ok=True)
                generation.rmdir()
                raise
            retired = baseline.previous if baseline else None
            if retired is not None and retired != previous:
                old_directory = generation_path(index, retired)
                try:
                    (old_directory / "graph.db").unlink(missing_ok=True)
                    old_directory.rmdir()
                except OSError:
                    logger.warning("knowledge_retirement_deferred")

    return RefreshResult(
        strategy, commit, sum(c.status not in {"D", "R"} for c in delta),
        sum(c.status == "D" for c in delta), sum(c.status == "R" for c in delta), impacted, reason,
    )


def rollback(cache: Path, project: ProjetoRegistrado) -> RefreshResult:
    if cache.resolve().is_relative_to(Path(project.path_container).resolve()):
        raise KnowledgeRefreshError("cache_inside_project_checkout")
    index = project_index(cache.resolve(), project)
    with _publication_lock(index):
        active = load_publication(index)
        if active is None or active.previous is None:
            raise KnowledgeRefreshError("no_previous_publication")
        old = active.previous
        _validate_index(generation_path(index, old) / "graph.db")
        _publish(index, Publication(old, active.current))
    return RefreshResult("rollback", old.commit)


def main() -> int:
    from local_chat_gateway.config import get_settings

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="ID em projects.local.yaml")
    parser.add_argument("--rollback", action="store_true")
    args = parser.parse_args()
    settings = get_settings()
    projects = carregar_projetos(
        projects_yaml_path=settings.projects_local_yaml,
        projects_root_path_host=settings.projects_root_path,
    )
    candidates = [project for project in projects if project.id == args.project]
    if len(candidates) != 1:
        parser.error("projeto ausente ou ambíguo no catálogo")
    cache = Path(settings.gateway_db_path).resolve().parent / "knowledge"
    try:
        result = (rollback if args.rollback else refresh)(cache, candidates[0])
    except (KnowledgeRefreshError, OSError, ValueError, sqlite3.Error) as exc:
        logger.error("knowledge_refresh_failed: %s", type(exc).__name__)
        return 1
    print(json.dumps(asdict(result), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
