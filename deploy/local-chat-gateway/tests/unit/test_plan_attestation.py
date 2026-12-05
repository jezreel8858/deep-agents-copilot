"""Checks for the Gateway's external R-064 plan evidence."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from local_chat_gateway import plan_attestation
from local_chat_gateway.config import Settings
from local_chat_gateway.plan_attestation import load_plan_attestation

WORKFLOW = "WORKFLOW-GOVERNANCE-MAINTENANCE"
PLAN_REF = "docs/plans/implementation/20261130-181000-governance-maintenance-test-plan.md"
TARGET = "src/main.py"
AGENT = "developer"


class Evidence:
    def __init__(self, tmp_path: Path) -> None:
        self.project = (tmp_path / "project").resolve()
        self.project.mkdir()
        self.provider = tmp_path.resolve() / "authority" / "plans.json"
        self.provider.parent.mkdir()
        self.plan = self.project / PLAN_REF
        self.plan.parent.mkdir(parents=True)
        self.metadata = {
            "status": "APPROVED",
            "approved": True,
            "author": "test-planner",
            "created_at": "2026-11-30",
            "workflow": WORKFLOW,
            "related-planning-doc": "docs/plans/governance/20261130-180000-test-plan.md",
            "plan_type": "implementation",
            "tier": "full",
            "plan_ref": PLAN_REF,
            "allowed_files": ["src/**/*.py"],
        }
        self.record = {
            "project_id": "project",
            "project_root": str(self.project),
            "workflow": WORKFLOW,
            "agent": AGENT,
            "authorizer": "operator",
            "revision": "revision-1",
            "expires_at": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
            "plan_ref": PLAN_REF,
        }
        self.write_plan()
        self.write_provider()

    def write_plan(self, frontmatter: str | None = None) -> None:
        frontmatter = yaml.safe_dump(self.metadata) if frontmatter is None else frontmatter
        self.plan.write_bytes(f"---\n{frontmatter}---\n".encode("utf-8"))
        patterns = json.dumps(self.metadata["allowed_files"], ensure_ascii=False, separators=(",", ":"))
        self.record["plan_sha256"] = hashlib.sha256(self.plan.read_bytes()).hexdigest()
        self.record["allowed_files_sha256"] = hashlib.sha256(patterns.encode("utf-8")).hexdigest()

    def write_provider(self, *entries: dict) -> None:
        self.provider.write_text(
            json.dumps({"version": 1, "attestations": entries or [self.record]}), encoding="utf-8"
        )

    def load(self, **overrides):
        context = {
            "project_id": "project",
            "project_root": self.project,
            "workspace_roots": (self.project,),
            "workflow": WORKFLOW,
            "agent": AGENT,
            "relative_target": TARGET,
        }
        context.update(overrides)
        settings = Settings(gateway_approved_plan_attestations_path=self.provider, _env_file=None)
        return load_plan_attestation(settings, **context)


@pytest.fixture
def evidence(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(plan_attestation, "_operator_source_is_read_only", lambda path, fd: True)
    return Evidence(tmp_path)


@pytest.mark.parametrize("target", [TARGET, "src/pkg/nested.py"])
def test_attestation_binds_physical_plan_and_matches_globstar(evidence, target) -> None:
    attestation = evidence.load(relative_target=target)
    assert attestation is not None
    assert attestation.project_root == evidence.project
    assert attestation.plan_ref == PLAN_REF
    assert attestation.revision == "revision-1"
    assert attestation.authorizer == "operator"
    assert attestation.plan_sha256 == evidence.record["plan_sha256"]
    assert attestation.allowed_files_sha256 == evidence.record["allowed_files_sha256"]
    assert attestation.allowed_files == ("src/**/*.py",)


@pytest.mark.parametrize(
    "change",
    [
        {"project_id": "other"},
        {"workflow": "WORKFLOW-BUG-FIX"},
        {"agent": "other"},
        {"relative_target": "docs/not-in-plan.py"},
        {"relative_target": "src/../main.py"},
        {"relative_target": "src\\main.py"},
        {"relative_target": "src/CON.py"},
    ],
)
def test_attestation_recuses_other_context_or_path(evidence, change) -> None:
    assert evidence.load(**change) is None


def test_revocation_and_rotation_revalidated_without_cache(evidence) -> None:
    approved = evidence.load()
    assert approved is not None
    evidence.record["revision"] = "revision-2"
    evidence.write_provider()
    renewed = evidence.load()
    assert renewed is not None and renewed != approved
    evidence.provider.unlink()
    assert evidence.load() is None


@pytest.mark.parametrize("reason", ["plan_sha256", "allowed_files_sha256", "expires_at", "duplicate"])
def test_rejects_invalid_attestation_record(evidence, reason) -> None:
    if reason == "duplicate":
        evidence.write_provider(evidence.record, evidence.record)
    else:
        evidence.record[reason] = (
            "0" * 64 if reason != "expires_at" else "2000-01-01T00:00:00+00:00"
        )
        evidence.write_provider()
    assert evidence.load() is None


def test_inactive_duplicate_does_not_ambiguate_active_record(evidence) -> None:
    expired = {**evidence.record, "expires_at": "2000-01-01T00:00:00+00:00"}
    evidence.write_provider(expired, evidence.record)
    assert evidence.load() is not None


@pytest.mark.parametrize(
    "change",
    [
        {"status": "DRAFT"},
        {"approved": "true"},
        {"approved": False},
        {"plan_type": "governance"},
        {"plan_ref": "docs/plans/implementation/mismatch.md"},
        {"allowed_files": []},
        {"allowed_files": [42]},
        {"allowed_files": ["src/../**"]},
    ],
)
def test_rejects_attributed_but_invalid_physical_plan(evidence, change) -> None:
    evidence.metadata.update(change)
    evidence.write_plan()
    evidence.write_provider()
    assert evidence.load() is None


def test_rejects_duplicate_json_and_yaml_keys(evidence) -> None:
    evidence.provider.write_text(
        '{"version":1,"version":1,"attestations":[]}', encoding="utf-8"
    )
    assert evidence.load() is None
    duplicate_key = yaml.safe_dump(evidence.metadata) + "status: IN_PROGRESS\n"
    evidence.write_plan(duplicate_key)
    evidence.write_provider()
    assert evidence.load() is None


def test_rejects_provider_under_any_workspace(evidence, tmp_path) -> None:
    other_workspace = (tmp_path / "other-workspace").resolve()
    other_workspace.mkdir()
    evidence.provider = other_workspace / "authority.json"
    evidence.write_provider()
    assert evidence.load(workspace_roots=(evidence.project, other_workspace)) is None


def test_rejects_plan_attestation_and_target_symlinks(evidence, tmp_path) -> None:
    try:
        provider_link = tmp_path.resolve() / "provider-link.json"
        provider_link.symlink_to(evidence.provider)
    except OSError as exc:
        pytest.skip(f"creation of symlink unavailable: {type(exc).__name__}")
    external_provider = evidence.provider
    evidence.provider = provider_link
    assert evidence.load() is None
    evidence.provider = external_provider

    external_plan = tmp_path.resolve() / "external-plan.md"
    evidence.plan.replace(external_plan)
    evidence.plan.symlink_to(external_plan)
    assert evidence.load() is None
    evidence.plan.unlink()
    external_plan.replace(evidence.plan)

    external_src = tmp_path.resolve() / "external-src"
    external_src.mkdir()
    (evidence.project / "src").symlink_to(external_src, target_is_directory=True)
    assert evidence.load() is None


def test_attestation_rejects_after_approval_digest_change(evidence, caplog) -> None:
    caplog.set_level("INFO", logger="local_chat_gateway.plan_attestation")
    assert evidence.load() is not None
    evidence.plan.write_bytes(evidence.plan.read_bytes() + b"\nMaterial scope changed.\n")
    assert evidence.load() is None
    assert "reason_code=plan_digest_mismatch" in caplog.text
    assert "revision-1" not in caplog.text
    assert str(evidence.provider) not in caplog.text

def test_rejects_target_hard_link(evidence, tmp_path) -> None:
    outside = tmp_path / "outside"
    outside.write_bytes(b"unchanged")
    target = evidence.project / TARGET
    target.parent.mkdir()
    try:
        os.link(outside, target)
    except OSError as exc:
        pytest.skip(f"creation of hard link unavailable: {type(exc).__name__}")
    assert evidence.load() is None


def test_scope_contains_only_configured_path_segments(evidence) -> None:
    evidence.metadata["allowed_files"] = ["src/one/*.py", "other/", "data/[test].txt", "desc/**"]
    evidence.write_plan()
    evidence.write_provider()
    for target in ("src/one/main.py", "other/nested/a.txt", "data/[test].txt", "desc/a.txt"):
        assert evidence.load(relative_target=target) is not None
    for target in ("src/one/more/main.py", "otherwise/a.txt", "other", "data/t.txt", "desc"):
        assert evidence.load(relative_target=target) is None


@pytest.mark.parametrize("drift", [
    None, "rotated_operator", "revoked_plan", "changed_plan_after_binding", "another_project", "checkpoint",
    "different_target", "different_capability", "different_pipeline", "different_dispatch",
    "dispatch_changed_at_consume", "fast_effect",
])
def test_gateway_authorizer_revalidates_trusted_state(
    evidence: Evidence, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, drift: str | None
) -> None:
    from local_chat_gateway.api import routes
    from local_chat_gateway.projects_catalog import ProjetoRegistrado
    from local_chat_gateway.session_store import SessionStore

    settings = Settings(
        gateway_api_key="base-token",
        gateway_operator_approval_token="operator-token",
        gateway_approved_plan_attestations_path=evidence.provider,
        gateway_workspace_dir=str(evidence.project),
        gateway_permission_mode="apply",
        gateway_governance_permissions=True,
        _env_file=None,
    )
    project = ProjetoRegistrado("project", "Project", str(evidence.project))
    projects = [project]
    monkeypatch.setattr(routes, "carregar_projetos", lambda **_: projects)
    store = SessionStore(tmp_path / "write-guard.db")
    session = store.create_session("live-session")
    graph = {
        "dispatch_id": "dispatch-one", "trace": "trace-one", "workflow": WORKFLOW,
        "profile": "FAST" if drift == "fast_effect" else "STANDARD",
        "locked": True, "scope": {"plan_ref": PLAN_REF, "allowed_files": evidence.metadata["allowed_files"]},
        "pipeline": {"etapas": [{
            "n": 4, "step_id": "implementacao", "agent": "@" + AGENT, "agent_mode": "default",
            "effect_class": "workspace_write", "mutates": False, "gate": "none",
        }]}, "completed": {},
    }

    def save_dispatch(state):
        previous = store.get_session(session.session_id)
        assert previous is not None
        assert store.persistir_estado_turno(
            previous, checkpoint_id=None, fase="workflow", workflow=WORKFLOW, etapa=4,
            agente_ativo=AGENT, aprovacoes={}, projeto_escopo=f"project:{evidence.project}",
            write_revision="turn-one", graph_workflow=state,
        )

    save_dispatch(graph)
    authorize = routes._build_write_authorizer(
        lambda: settings, store, session_id=session.session_id, revision="turn-one",
        project_id="project", project_root=evidence.project, workflow=WORKFLOW, agent=AGENT,
        dispatch_id="dispatch-one",
    )
    target = evidence.project / TARGET
    assert authorize(evidence.project / "docs/not-allowed.md", None, None) is None
    binding = authorize(target, None, None)
    if drift == "fast_effect":
        assert binding is None
        assert store.get_session(session.session_id).write_revision == "turn-one"
        return
    assert binding is not None
    assert (binding.dispatch_id, binding.workflow_trace_id, binding.step_id, binding.agent_mode) == (
        "dispatch-one", "trace-one", "implementacao", "default",
    )
    assert binding.relative_target == TARGET and binding.effect_class == "workspace_write"
    assert binding.plan == evidence.load()
    assert binding.plan.plan_sha256 == hashlib.sha256(evidence.plan.read_bytes()).hexdigest()

    if drift == "rotated_operator":
        from pydantic import SecretStr
        settings = settings.model_copy(
            update={"gateway_operator_approval_token": SecretStr("new-operator-token")},
        )
    elif drift == "revoked_plan":
        evidence.provider.unlink()
    elif drift == "changed_plan_after_binding":
        evidence.plan.write_bytes(evidence.plan.read_bytes() + b"\nMaterial scope changed.\n")
    elif drift == "another_project":
        projects[:] = [ProjetoRegistrado("other", "Other", str(evidence.project))]
    elif drift == "checkpoint":
        store.record_checkpoint("new", session.session_id, "Review project change")

    elif drift == "different_target":
        target = evidence.project / "src/other.py"
        assert authorize(target, None, None) is not None
    elif drift == "different_capability":
        save_dispatch({**graph, "pipeline": {"etapas": [
            {**graph["pipeline"]["etapas"][0], "agent_mode": "database"},
        ]}})
    elif drift == "different_pipeline":
        save_dispatch({**graph, "pipeline": {**graph["pipeline"], "graph_generation": 2}})
    elif drift == "different_dispatch":
        save_dispatch({**graph, "dispatch_id": "dispatch-two"})
    elif drift == "dispatch_changed_at_consume":
        consume = store.consume_write_revision

        def swap_dispatch(**kwargs):
            save_dispatch({**graph, "dispatch_id": "dispatch-two"})
            return consume(**kwargs)

        monkeypatch.setattr(store, "consume_write_revision", swap_dispatch)

    assert authorize(target, binding, "approved-nonce") == (binding if drift is None else None)
    assert authorize(target, binding, "approved-nonce") is None
    saved = store.get_session(session.session_id)
    expected_revision = {None: "approved-nonce", "checkpoint": None}.get(drift, "turn-one")
    assert saved.write_revision == expected_revision
    if drift is None:
        followup = authorize(target, None, None)
        assert followup is not None
        assert authorize(target, followup, "followup-nonce") == followup
        assert store.get_session(session.session_id).write_revision == "followup-nonce"

def test_provider_rejects_unverified_source(tmp_path: Path, caplog) -> None:
    caplog.set_level("INFO", logger="local_chat_gateway.plan_attestation")
    evidence = Evidence(tmp_path)
    assert evidence.load() is None
    assert "reason_code=untrusted_provider_mount" in caplog.text


@pytest.mark.parametrize(
    "scenario,allowed",
    [
        ("protected", True),
        ("readonly_nonroot_ancestor", True),
        ("writable_source", False),
        ("nonroot_ancestor", False),
        ("group_writable_ancestor", False),
        ("other_writable_ancestor", False),
        ("ancestor_symlink", False),
        ("changed_file", False),
        ("root_process", False),
        ("unsupported", False),
        ("missing_probe", False),
    ],
)
def test_operator_source_requires_os_trust_boundary(monkeypatch, scenario, allowed) -> None:
    class Source:
        parents = ("/mnt/operator", "/mnt", "/")

        def lstat(self):
            return SimpleNamespace(st_dev=10, st_ino=99 if scenario == "changed_file" else 12)

    class Directory(str):
        def lstat(self):
            mode = stat.S_IFDIR | 0o755
            if self == "/mnt/operator":
                if scenario == "group_writable_ancestor":
                    mode |= stat.S_IWGRP
                if scenario == "other_writable_ancestor":
                    mode |= stat.S_IWOTH
                if scenario == "ancestor_symlink":
                    mode = stat.S_IFLNK | 0o777
            nonroot_parent = scenario in {"nonroot_ancestor", "readonly_nonroot_ancestor"}
            return SimpleNamespace(
                st_uid=1000 if self == "/mnt/operator" and nonroot_parent else 0,
                st_mode=mode,
            )

    source = Source()
    source.parents = tuple(Directory(part) for part in source.parents)
    fs_readonly = 1
    platform = SimpleNamespace(
        name="nt" if scenario == "unsupported" else "posix",
        ST_RDONLY=fs_readonly,
        geteuid=lambda: 0 if scenario == "root_process" else 1000,
        fstatvfs=lambda fd: SimpleNamespace(
            f_flag=0 if scenario == "writable_source" else fs_readonly
        ),
        statvfs=lambda directory: SimpleNamespace(
            f_flag=fs_readonly
            if directory == "/mnt/operator" and scenario == "readonly_nonroot_ancestor"
            else 0
        ),
        fstat=lambda fd: SimpleNamespace(st_dev=10, st_ino=12),
    )
    if scenario == "missing_probe":
        del platform.fstatvfs
    monkeypatch.setattr(plan_attestation, "os", platform)
    assert plan_attestation._operator_source_is_read_only(source, 123) is allowed

@pytest.fixture
def canonical_microtask():
    root = next(parent for parent in Path(__file__).parents if (parent / ".github/skills").is_dir())
    template = (root / ".github/skills/specialist-hybrid-advisory-implementation-patterns"
                / "references/plan-template-implementation.md").read_text(encoding="utf-8")
    matrix = template[template.index("## Matriz de Micro-Tarefas"):]
    section = matrix[:matrix.index("## Parecer do Revisor")]
    return section


@pytest.fixture
def verification_gateway(evidence, tmp_path, monkeypatch, canonical_microtask):
    from local_chat_gateway import sdk_session
    from local_chat_gateway.api import routes
    from local_chat_gateway.projects_catalog import ProjetoRegistrado
    from local_chat_gateway.session_store import SessionStore

    module = evidence.project / "src"
    module.mkdir()
    project = ProjetoRegistrado("project", "Project", str(evidence.project))
    monkeypatch.setattr(routes, "carregar_projetos", lambda **_: [project])
    monkeypatch.setattr(sdk_session, "_identificador_e_seguro_nativo", lambda request: ("shell", False))
    settings = Settings(
        gateway_api_key="base-token",
        gateway_operator_approval_token="operator-token",
        gateway_approved_plan_attestations_path=evidence.provider,
        gateway_workspace_dir=str(evidence.project),
        gateway_permission_mode="apply",
        gateway_governance_permissions=True,
        _env_file=None,
    )
    store = SessionStore(tmp_path / "verification-guard.db")
    stage_id = "implementacao"

    def setup(agent, command, *, scenario=None):
        owner = "test-engineer" if scenario == "other_owner" else agent
        task = canonical_microtask.replace("<executor-canônico>", owner).replace(
            "<Título objetivo da micro-tarefa>", "Valida o build do módulo"
        ).replace("caminho/do/arquivo.ext", TARGET).replace(
            "<comando determinístico de verificação>", command
        )
        stage_targets = [TARGET]
        if scenario in {"outside_allowlist", "outside_stage", "outside_module"}:
            extra = "docs/other.md" if scenario != "outside_stage" else "src/other.py"
            if scenario == "outside_module":
                evidence.metadata["allowed_files"].append(extra)
                evidence.write_plan()
            task = task.replace(f"  - `{TARGET}`\n", f"  - `{TARGET}`\n  - `{extra}`\n")
            if scenario != "outside_stage":
                stage_targets.append(extra)
        if scenario == "missing_command":
            task = task.replace(f"```bash\n{command}\n```\n", "")
        if scenario == "multiline_command":
            task = task.replace(f"{command}\n```", f"{command}\nnpm test\n```")
        if scenario == "fenced_example":
            task = f"````markdown\n{task}````\n"
        if scenario == "duplicate_task":
            task += task[task.index("### "):]
        content = evidence.plan.read_text(encoding="utf-8") + "\n" + task
        evidence.plan.write_bytes(content.replace("\n", "\r\n").encode("utf-8"))
        evidence.record["plan_sha256"] = hashlib.sha256(evidence.plan.read_bytes()).hexdigest()
        evidence.record["agent"] = agent
        evidence.write_provider()
        if scenario == "tampered_plan":
            with evidence.plan.open("ab") as stream:
                stream.write(b"\nAlterado depois da assinatura.\n")

        session = store.create_session("verification-session")
        graph = {
            "locked": True,
            "scope": {"plan_ref": PLAN_REF, "allowed_files": evidence.metadata["allowed_files"]},
            "pipeline": {"etapas": [{
                "step_id": "outra_etapa" if scenario == "other_step" else stage_id,
                "agent": "@" + agent,
                "technical_context": {"@" + agent: {"target_files": stage_targets}},
            }]},
            "completed": {},
        }
        assert store.persistir_estado_turno(
            session, checkpoint_id=None, fase="workflow", workflow=WORKFLOW, etapa=4,
            agente_ativo=agent, aprovacoes={}, projeto_escopo=f"project:{evidence.project}",
            write_revision="turn-one", graph_workflow=graph,
        )
        plan_authorizer = routes._build_write_authorizer(
            lambda: settings, store, session_id=session.session_id, revision="turn-one",
            project_id="project", project_root=evidence.project, workflow=WORKFLOW, agent=agent,
        )
        authorize = routes._build_verification_authorizer(
            plan_authorizer, store, session_id=session.session_id, step_id=stage_id,
            project_root=evidence.project, module=module, agent=agent, stage_targets=tuple(stage_targets),
        )

        def handler(phases, approved=True):
            return routes._governance_permission_handler(
                sessao=SimpleNamespace(agente_ativo=agent), evento=None, tabela=None, catalogo=None,
                checkpoint_aberto=False, workspace_root=evidence.project, permission_mode="apply",
                governance_root=evidence.project / ".github", working_directory=module,
                enable_workflow_writes=False, compiled_stage_approved=approved,
                technical_phases=frozenset(phases), verification_authorizer=authorize,
            )

        requested_command = {"different_command": "npm run lint", "padded_command": command + " "}.get(
            scenario, command
        )
        request = SimpleNamespace(
            full_command_text=requested_command,
            commands=[object()],
            resolved_working_directory=str(evidence.project if scenario == "other_module" else module),
            request_sandbox_bypass=False, request_sandbox_permissive=scenario == "permissive_sandbox",
            has_write_file_redirection=False, possible_paths=[], possible_urls=[],
        )

        def native(phases=("terminal",), approved=True):
            return sdk_session._native_non_write_allowed(request, {}, handler(phases, approved), "apply")

        return request, handler, native

    return setup


@pytest.mark.parametrize("agent,command,allowed", [
    ("developer", "npm run build", True),
    ("developer", "npm run lint", True),
    ("developer", "npm run type-check", True),
    ("developer", "npm run typecheck", True),
    ("developer", "npm test", True),
    ("developer", "npm ls", True),
    ("test-engineer", "npm run test", True),
    ("test-engineer", "npm run build", False),
    ("arch-advisor", "npm run build", False),
    ("developer", "npm exec something", False),
    ("developer", "npm run build && git reset", False),
    ("developer", "python -m pytest", False),
])
def test_attested_verification_through_the_gateway_sdk_bridge(evidence, verification_gateway, agent, command, allowed):
    request, handler, native = verification_gateway(agent, command)
    assert native() is allowed
    approved = evidence.load(agent=agent)
    assert approved is not None
    assert approved.verification_commands == (
        plan_attestation.VerificationTask("T-01", agent, (TARGET,), command),
    )

    assert not native(phases=())
    assert not native(approved=False)
    assert not handler({"terminal"})("write", {"path": str(evidence.project / TARGET)})
    assert not handler({"terminal"})("mcp_context-mode_ctx_execute", {"code": "anything"})
    assert not handler({"terminal"})("mcp_context-mode_ctx_batch", {"commands": [command]})
    assert handler({"terminal"})("mcp_context-mode_ctx_search", {"query": "test"})
    request.possible_paths = ["outside"]
    request.resolved_paths = {"outside": str(evidence.project.parent / "outside")}
    assert not native()


@pytest.mark.parametrize("scenario", [
    "missing_command", "different_command", "other_owner", "outside_allowlist", "other_module",
    "tampered_plan", "permissive_sandbox", "other_step", "outside_stage", "outside_module",
    "fenced_example", "duplicate_task", "multiline_command", "padded_command",
])
def test_gateway_rejects_unbound_verification(verification_gateway, scenario):
    _, _, native = verification_gateway("developer", "npm run build", scenario=scenario)
    assert not native()

def test_approved_snapshot_promotion_and_document_transition(evidence, tmp_path):
    approved = evidence.plan.read_bytes()
    approved_digest = hashlib.sha256(approved).hexdigest()
    draft = approved.replace(b"approved: true", b"approved: false").replace(
        b"status: APPROVED", b"status: DRAFT",
    )
    assert draft != approved
    draft_digest = hashlib.sha256(draft).hexdigest()

    # A review hash identifies the DRAFT, not the physically approved plan.
    evidence.record["plan_sha256"] = draft_digest
    evidence.write_provider()
    assert evidence.load() is None
    evidence.record["plan_sha256"] = approved_digest
    evidence.write_provider()
    attested = evidence.load()
    assert attested is not None and attested.plan_sha256 == approved_digest

    index = tmp_path / "execution-index.json"
    index.write_text(json.dumps({"point": "P1", "draft": draft_digest, "approved": approved_digest}))
    assert evidence.plan.read_bytes() == approved
    assert evidence.load() == attested

    # Keep the execution digest historical when a documentary transition occurs.
    reviewed = approved.replace(b"status: APPROVED", b"status: REVIEW_PENDING")
    evidence.plan.write_bytes(reviewed)
    assert evidence.load() is None
    assert json.loads(index.read_text())["approved"] == approved_digest
    assert hashlib.sha256(evidence.plan.read_bytes()).hexdigest() != approved_digest
