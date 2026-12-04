"""Verify deployment-controlled plan attestations before Gateway file writes."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import stat
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime, timezone
from fnmatch import fnmatchcase
from pathlib import Path, PureWindowsPath

import yaml
from governance_runner.policy import decide_path_scope
from yaml.nodes import MappingNode

from .config import Settings, operator_credential_fingerprint

__all__ = ["PlanAttestation", "load_plan_attestation", "operator_credential_fingerprint"]

_LOG = logging.getLogger(__name__)
_MAX_DOCUMENT_BYTES = 1_048_576
_MAX_SCOPE_PATTERNS = 1024
_MAX_PATH_LENGTH = 4096
_DIGEST = re.compile(r"[0-9a-f]{64}")
_PLAN_REF = re.compile(r"docs/plans/implementation/\d{8}-\d{6}-[a-z0-9]+(?:-[a-z0-9]+)*\.md")

_ATTESTATION_IDENTITY = ("project_id", "project_root", "workflow", "agent")
_ATTESTATION_FIELDS = frozenset((*_ATTESTATION_IDENTITY, "authorizer", "revision", "expires_at",
                                 "plan_ref", "plan_sha256", "allowed_files_sha256"))


@dataclass(frozen=True, slots=True)
class VerificationTask:
    task_id: str
    owner_agent: str
    target_files: tuple[str, ...]
    command: str


@dataclass(frozen=True, slots=True)
class PlanAttestation:
    project_id: str
    project_root: Path
    workflow: str
    agent: str
    authorizer: str
    revision: str
    expires_at: datetime
    plan_ref: str
    plan_sha256: str
    allowed_files_sha256: str
    allowed_files: tuple[str, ...]
    verification_commands: tuple[VerificationTask, ...] = ()


class _InvalidAttestation(ValueError):
    """Carries a stable reason suitable for audit logging."""


def _unique_keys(items: list[tuple[object, object]]) -> dict:
    data: dict = {}
    for key, value in items:
        if not isinstance(key, str) or key in data:
            raise _InvalidAttestation("duplicate_or_invalid_key")
        data[key] = value
    return data


class _UniquePlanLoader(yaml.SafeLoader):
    """YAML frontmatter loader with unambiguous mapping keys."""

    def construct_mapping(self, node: MappingNode, deep: bool = False) -> dict:
        if isinstance(node, MappingNode):
            self.flatten_mapping(node)
        return _unique_keys(self.construct_pairs(node, deep=deep))


def _operator_source_is_read_only(path: Path, descriptor: int) -> bool:
    """Verify an OS-backed read-only mount with a protected path to the source."""

    if os.name != "posix" or not all(
        hasattr(os, name) for name in ("geteuid", "fstatvfs", "statvfs", "ST_RDONLY")
    ):
        return False
    if os.geteuid() == 0 or not os.fstatvfs(descriptor).f_flag & os.ST_RDONLY:
        return False

    for directory in reversed(path.parents):
        permissions = directory.lstat()
        if not stat.S_ISDIR(permissions.st_mode):
            return False
        if not os.statvfs(directory).f_flag & os.ST_RDONLY and (
            permissions.st_uid != 0 or permissions.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
        ):
            return False

    opened = os.fstat(descriptor)
    current = path.lstat()
    return (opened.st_dev, opened.st_ino) == (current.st_dev, current.st_ino)


def _read_regular(path: Path, *, trusted_source: bool = False) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise _InvalidAttestation("not_regular_file")
        if trusted_source:
            writable_by_others = os.name == "posix" and info.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
            if info.st_nlink != 1 or writable_by_others:
                raise _InvalidAttestation("untrusted_provider_permissions")
            if not _operator_source_is_read_only(path, stream.fileno()):
                raise _InvalidAttestation("untrusted_provider_mount")
        data = stream.read(_MAX_DOCUMENT_BYTES + 1)
    if len(data) > _MAX_DOCUMENT_BYTES:
        raise _InvalidAttestation("document_too_large")
    return data


def _canonical(path: Path, *, strict: bool) -> Path:
    if not path.is_absolute() or path.resolve(strict=strict) != path:
        raise _InvalidAttestation("path_not_canonical")
    for member in (path, *path.parents):
        if member.is_symlink() or getattr(member, "is_junction", lambda: False)():
            raise _InvalidAttestation("path_not_canonical")
    return path


def _provider_path(settings: Settings, workspace_roots: tuple[Path, ...], root: Path) -> Path:
    configured = settings.gateway_approved_plan_attestations_path
    if configured is None:
        raise _InvalidAttestation("provider_not_configured")
    source = _canonical(configured, strict=True)
    roots = (root, *workspace_roots, settings.governance_github_dir.parent)
    mount = Path(settings.gateway_workspace_dir)
    if mount.is_absolute():
        roots += (mount,)
    for protected in roots:
        if not protected.is_absolute():
            raise _InvalidAttestation("workspace_root_not_absolute")
        if source.is_relative_to(protected.resolve()) or source.is_relative_to(protected):
            raise _InvalidAttestation("provider_inside_workspace")
    return source


def _required_text(record: dict, field: str) -> str:
    value = record.get(field)
    if not isinstance(value, str) or not value or value.strip() != value or len(value) > _MAX_PATH_LENGTH:
        raise _InvalidAttestation("attestation_field_invalid")
    return value


def _expires_at(record: dict) -> datetime:
    expires_at = datetime.fromisoformat(_required_text(record, "expires_at"))
    if expires_at.utcoffset() is None:
        raise _InvalidAttestation("invalid_expiration_timezone")
    return expires_at.astimezone(timezone.utc)


def _find_attestation(
    raw: bytes, *, root: Path, project_id: str, workflow: str, agent: str
) -> tuple[dict, datetime]:
    data = json.loads(raw, object_pairs_hook=_unique_keys)
    if (
        not isinstance(data, dict) or data.keys() != {"version", "attestations"}
        or type(data["version"]) is not int or data["version"] != 1
    ):
        raise _InvalidAttestation("provider_schema_invalid")
    records = data.get("attestations")
    if not isinstance(records, list):
        raise _InvalidAttestation("provider_schema_invalid")
    matching: list[tuple[dict, datetime]] = []
    now = datetime.now(timezone.utc)
    for record in records:
        if not isinstance(record, dict) or record.keys() != _ATTESTATION_FIELDS:
            raise _InvalidAttestation("provider_schema_invalid")
        identity = tuple(_required_text(record, name) for name in _ATTESTATION_IDENTITY)
        if identity != (project_id, str(root), workflow, agent):
            continue
        expires_at = _expires_at(record)
        if expires_at > now:
            matching.append((record, expires_at))
    if len(matching) != 1:
        reason = "attestation_ambiguous" if matching else "attestation_not_active"
        raise _InvalidAttestation(reason)
    return matching[0]


def _portable_parts(value: str, *, pattern: bool = False) -> tuple[str, ...]:
    if not value or len(value) > _MAX_PATH_LENGTH or any(
        char in value for char in '\\:<>|"?'
    ) or any(ord(char) < 32 for char in value) or (not pattern and "*" in value):
        raise _InvalidAttestation("invalid_scope_path")
    parts = tuple(value.removesuffix("/").split("/") if pattern else value.split("/"))
    if any(
        not part or part in {".", ".."} or part.endswith((".", " "))
        or PureWindowsPath(part).is_reserved()
        for part in parts
    ):
        raise _InvalidAttestation("invalid_scope_path")
    if pattern and (
        (value.endswith("/") and "*" in value)
        or any("**" in part and part != "**" for part in parts)
    ):
        raise _InvalidAttestation("invalid_scope_pattern")
    return parts


def _match_scope(relative_target: str, pattern: str) -> bool:
    if pattern.endswith("/"):
        return relative_target.startswith(pattern)
    target = relative_target.split("/")
    segments = pattern.split("/")
    matches = [True, *([False] * len(target))]
    for position, segment in enumerate(segments):
        if segment == "**":
            if position and position == len(segments) - 1:
                matches = [False, *matches[:-1]]
            for index in range(1, len(matches)):
                matches[index] = matches[index] or matches[index - 1]
        else:
            literal_brackets = segment.replace("[", "[[]")
            matches = [False] + [
                previous and fnmatchcase(part, literal_brackets)
                for previous, part in zip(matches, target)
            ]
    return matches[-1]


def _plan_allowed_files(content: bytes, *, plan_ref: str, workflow: str) -> tuple[str, ...]:
    lines = content.decode("utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise _InvalidAttestation("plan_frontmatter_missing")
    end = lines.index("---", 1)
    metadata = yaml.load("\n".join(lines[1:end]), Loader=_UniquePlanLoader)
    if not isinstance(metadata, dict):
        raise _InvalidAttestation("plan_frontmatter_invalid")
    status = metadata.get("status")
    if not isinstance(status, str) or status.upper() not in {"APPROVED", "IN_PROGRESS"}:
        raise _InvalidAttestation("plan_not_executable")
    if metadata.get("approved") is not True:
        raise _InvalidAttestation("plan_not_approved")
    if metadata.get("plan_type") != "implementation" or metadata.get("plan_ref") != plan_ref:
        raise _InvalidAttestation("plan_identity_invalid")
    workflow_fields = tuple(metadata[key] for key in ("workflow", "workflow_id") if key in metadata)
    if not workflow_fields or any(value != workflow for value in workflow_fields):
        raise _InvalidAttestation("plan_workflow_mismatch")
    _required_text(metadata, "author")
    _required_text(metadata, "related-planning-doc")
    tier = metadata.get("tier")
    created_at = metadata.get("created_at")
    if tier not in ("full", "light", "governance") or not isinstance(created_at, (str, date)):
        raise _InvalidAttestation("plan_frontmatter_invalid")
    date.fromisoformat(str(created_at))
    files = metadata.get("allowed_files")
    if not isinstance(files, list) or not files or len(files) > _MAX_SCOPE_PATTERNS:
        raise _InvalidAttestation("plan_scope_missing_or_invalid")
    if any(not isinstance(pattern, str) for pattern in files):
        raise _InvalidAttestation("plan_scope_missing_or_invalid")
    for pattern in files:
        _portable_parts(pattern, pattern=True)
    return tuple(files)


_PLAN_HEADING = re.compile(r" {0,3}#{1,3}(?:[ \t]+|$)")
_TASK_HEADING = re.compile(r" {0,3}###[ \t]+`(T-[0-9]+)`(?:[ \t]+|$)")
_TASK_FIELD = re.compile(
    r"- \*\*`(owner_agent|target_files|verification_command)`\*\*"
    r"(?: \([^\r\n]*\))?:?(?: (?P<value>.*))?"
)
_TASK_TARGET = re.compile(r"  - `([^`]+)`")
_TASK_OWNER = re.compile(r"`@([a-z][a-z0-9-]*)`")
_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})([^\r\n]*)")


def _plan_markdown(lines: list[str]) -> Iterator[tuple[str | None, tuple[str, ...] | None]]:
    """Yield visible lines and fenced blocks without parsing headings from examples."""
    fence = None
    block: list[str] = []
    in_comment = False
    for line in lines:
        if fence:
            if re.fullmatch(r" {0,3}" + re.escape(fence[0]) + r"{%d,}[ \t]*" % len(fence), line):
                yield language, tuple(block)
                fence = None
            else:
                block.append(line)
            continue
        if in_comment or "<!--" in line:
            in_comment = "-->" not in line.split("<!--", 1)[-1]
            yield None, ()
            continue
        opening = _FENCE.fullmatch(line)
        if opening:
            fence, language = opening.group(1), opening.group(2).strip()
            block.clear()
        else:
            yield line, None


def _read_verification_task(
    task_id: str,
    lines: list[tuple[str | None, tuple[str, ...] | None]],
    plan_files: tuple[str, ...],
) -> VerificationTask | None:
    fields = {}
    for index, (line, _) in enumerate(lines):
        match = _TASK_FIELD.fullmatch(line) if line is not None else None
        if match:
            key = match.group(1)
            if key in fields:
                return None
            fields[key] = (index, match.group("value"))
    if set(fields) != {"owner_agent", "target_files", "verification_command"}:
        return None

    owner = _TASK_OWNER.fullmatch(fields["owner_agent"][1] or "")
    targets_index, inline_targets = fields["target_files"]
    command_index, inline_command = fields["verification_command"]
    if owner is None or inline_targets or inline_command or command_index + 1 >= len(lines):
        return None

    targets = []
    for line, block in lines[targets_index + 1:]:
        if block is None and line is not None and line.startswith("- "):
            break
        if block is not None or line is None:
            return None
        if not line.strip():
            continue
        match = _TASK_TARGET.fullmatch(line)
        if not match:
            return None
        target = match.group(1)
        try:
            _portable_parts(target)
        except _InvalidAttestation:
            return None
        if not any(_match_scope(target, mask) for mask in plan_files):
            return None
        targets.append(target)
    language, command = lines[command_index + 1]
    if not targets or language != "bash" or command is None or len(command) != 1 or not command[0]:
        return None
    return VerificationTask(task_id, owner.group(1), tuple(targets), command[0])


def _verification_commands(content: bytes, plan_files: tuple[str, ...]) -> tuple[VerificationTask, ...]:
    """Read the microtasks from the pinned implementation plan's Markdown body."""
    # Frontmatter has already been validated by _plan_allowed_files().
    lines = content.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    body = lines[lines.index("---", 1) + 1:]
    tasks = {}
    task_id = None
    for line, block in _plan_markdown(body):
        if block is None and line is not None and _PLAN_HEADING.match(line):
            heading = _TASK_HEADING.match(line)
            task_id = heading.group(1) if heading else None
            if task_id is not None:
                # Repeated IDs are ambiguous even when only one section is valid.
                tasks[task_id] = None if task_id in tasks else []
        elif task_id is not None and tasks[task_id] is not None:
            tasks[task_id].append((line, block))
    return tuple(
        task for task_id, lines in tasks.items()
        if lines and (task := _read_verification_task(task_id, lines, plan_files)) is not None
    )


def load_plan_attestation(
    settings: Settings,
    *,
    project_id: str,
    project_root: Path,
    workspace_roots: tuple[Path, ...],
    workflow: str,
    agent: str,
    relative_target: str,
) -> PlanAttestation | None:
    """Re-read the external version-1 authority store and pinned plan for this write.

    Deployments must give the operator exclusive administration of the authority
    file and its ancestors and keep that authority separate from the workspace SDK.
    """

    try:
        if not project_id or not workflow or not agent:
            raise _InvalidAttestation("operation_identity_missing")
        root = _canonical(project_root, strict=True)
        if not root.is_dir():
            raise _InvalidAttestation("invalid_project_root")
        target = root.joinpath(*_portable_parts(relative_target))
        _canonical(target, strict=False)
        try:
            target_info = target.lstat()
        except FileNotFoundError:
            pass
        else:
            if not stat.S_ISREG(target_info.st_mode) or target_info.st_nlink != 1:
                raise _InvalidAttestation("target_not_unaliased_regular_file")
        source = _provider_path(settings, workspace_roots, root)
        record, expires_at = _find_attestation(
            _read_regular(source, trusted_source=True),
            root=root, project_id=project_id, workflow=workflow, agent=agent,
        )
        plan_ref = _required_text(record, "plan_ref")
        plan_sha256 = _required_text(record, "plan_sha256")
        scope_sha256 = _required_text(record, "allowed_files_sha256")
        if not _PLAN_REF.fullmatch(plan_ref):
            raise _InvalidAttestation("plan_reference_invalid")
        if not _DIGEST.fullmatch(plan_sha256) or not _DIGEST.fullmatch(scope_sha256):
            raise _InvalidAttestation("attestation_digest_invalid")
        plan_path = _canonical(root / plan_ref, strict=True)
        if not plan_path.is_relative_to(root):
            raise _InvalidAttestation("plan_path_outside_workspace")
        content = _read_regular(plan_path)
        if hashlib.sha256(content).hexdigest() != plan_sha256:
            raise _InvalidAttestation("plan_digest_mismatch")
        files = _plan_allowed_files(content, plan_ref=plan_ref, workflow=workflow)
        encoded_scope = json.dumps(files, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if hashlib.sha256(encoded_scope).hexdigest() != scope_sha256:
            raise _InvalidAttestation("plan_scope_digest_mismatch")
        decision = decide_path_scope(
            contained=target.is_relative_to(root),
            in_allowed_files=any(_match_scope(relative_target, pattern) for pattern in files),
        )
        if not decision.allowed:
            raise _InvalidAttestation(decision.reason_code)
        if expires_at <= datetime.now(timezone.utc):
            raise _InvalidAttestation("attestation_not_active")
        return PlanAttestation(
            project_id, root, workflow, agent,
            _required_text(record, "authorizer"), _required_text(record, "revision"),
            expires_at, plan_ref, plan_sha256, scope_sha256, files, _verification_commands(content, files),
        )
    except _InvalidAttestation as exc:
        _LOG.info("gateway_plan_attestation_denied reason_code=%s", exc)
    except (OSError, ValueError, RuntimeError, yaml.YAMLError):
        _LOG.info("gateway_plan_attestation_denied reason_code=attestation_unavailable_or_malformed")
    return None
