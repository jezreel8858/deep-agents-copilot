"""Local state publication and confined overlay updates."""

from __future__ import annotations

import hashlib
import json
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

import yaml

from local_chat_gateway.project_overlay import OverlayError, UniqueKeysLoader, load_overlay


OVERLAY = Path(".github/projects.local.yaml")
STATE = Path(".context/bootstrap/state.json")
TEMPLATE = OVERLAY.with_suffix(".yaml.example")


def local_path(root: Path, relative: Path) -> Path:
    target = root / relative
    if target.resolve() != target or target.is_symlink():
        raise OverlayError("redirected local path")
    return target


def read_state(root: Path) -> dict:
    path = local_path(root, STATE)
    if not path.exists():
        return {}
    state = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(state, dict) or state.get("schema_version") != 1:
        raise OverlayError("unknown local state version")
    return state


def write_atomic(path: Path, content: str | bytes) -> bool:
    encoded = content.encode("utf-8") if isinstance(content, str) else content
    if path.is_file() and path.read_bytes() == encoded:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            pending = Path(stream.name)
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(pending, path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return True


def recover_state(root: Path) -> tuple[dict, bool]:
    try:
        return read_state(root), False
    except (ValueError, UnicodeError):
        source = local_path(root, STATE)
        content = source.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        recovery = local_path(root, STATE.parent / "recovery" / f"{digest}.json")
        return {}, write_atomic(recovery, content)


def publish_state(root: Path, state: dict) -> bool:
    return write_atomic(local_path(root, STATE), json.dumps(state, ensure_ascii=True, indent=2) + "\n")


@contextmanager
def workspace_lock(root: Path):
    lock = local_path(root, STATE.parent / "operation.lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.touch(exist_ok=True)
    with lock.open("r+b") as stream:
        if os.name == "nt":
            import msvcrt
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise OverlayError("bootstrap operation already running") from None
        else:
            import fcntl
            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise OverlayError("bootstrap operation already running") from None
        yield


def read_projects(root: Path) -> dict:
    overlay = local_path(root, OVERLAY)
    if not overlay.exists():
        return {"projetos": []}
    return load_overlay(overlay)


def node_content_end(node) -> int:
    if isinstance(node, yaml.MappingNode) and node.value and not node.flow_style:
        return node_content_end(node.value[-1][1])
    if isinstance(node, yaml.SequenceNode) and node.value and not node.flow_style:
        return node_content_end(node.value[-1])
    return node.end_mark.index


def update_overlay(
    root: Path, data: dict, *, add: dict | None, remove: str | None, expected_hash: str,
) -> bool:
    overlay = local_path(root, OVERLAY)
    if remove and not overlay.exists():
        return False
    source = overlay if overlay.exists() else local_path(root, TEMPLATE)
    original = source.read_bytes()
    actual_hash = hashlib.sha256(original if source == overlay else b"").hexdigest()
    if actual_hash != expected_hash:
        raise OverlayError("project overlay changed before publication")
    text = original.decode("utf-8-sig").replace("\r\n", "\n")
    document = yaml.compose(text, Loader=UniqueKeysLoader)
    key, collection = next((k, v) for k, v in document.value if k.value == "projetos")
    entries = data["projetos"]
    item_index = next((i for i, entry in enumerate(entries) if entry["id"] == remove), None)
    if remove and item_index is None:
        return False

    if collection.flow_style or (remove and len(entries) == 1):
        rows = [entry for entry in entries if entry["id"] != remove] if remove else [*entries, add]
        rendered = yaml.safe_dump(rows, sort_keys=False, allow_unicode=True).rstrip()
        replacement = " []" if not rows else "\n" + rendered
        end = node_content_end(collection)
        start = key.end_mark.index + 1
        updated = text[:start] + replacement + text[end:]
    elif remove:
        item = collection.value[item_index]
        start = text.rfind("\n", 0, item.start_mark.index) + 1
        end = text.find("\n", node_content_end(item))
        updated = text[:start] + (text[end + 1:] if end != -1 else "")
    else:
        rendered = yaml.safe_dump([add], sort_keys=False, allow_unicode=True).rstrip()
        indent = " " * collection.start_mark.column
        row = "\n".join(indent + line for line in rendered.splitlines())
        end = text.find("\n", node_content_end(collection))
        end = len(text) if end == -1 else end
        updated = text[:end] + "\n" + row + text[end:]
    if b"\r\n" in original:
        updated = updated.replace("\n", "\r\n")
    if original.startswith(b"\xef\xbb\xbf"):
        updated = "\ufeff" + updated
    return write_atomic(overlay, updated)
