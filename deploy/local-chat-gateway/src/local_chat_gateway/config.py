"""config — Settings do gateway via pydantic-settings, lidas de .env.

As opções gerais estão em `.env.example`. A implantação de autorização de
operador está documentada em `docs/guides/governance-kernel.md`.
"""

from __future__ import annotations

import hashlib
import hmac
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_GOVERNANCE_CONTEXT_BUDGET_BYTES = 96 * 1024

PermissionMode = Literal["read_only", "propose", "apply"]

FORBIDDEN_GATEWAY_API_KEY = "change-me"


class InvalidGatewayConfigurationError(RuntimeError):
    """Erro de dominio: configuracao de startup do gateway e insegura ou invalida."""


def _default_governance_github_dir() -> Path:
    mounted = Path("/governance/.github")
    if mounted.is_dir():
        return mounted
    for parent in Path(__file__).resolve().parents:
        local = parent / ".github"
        if (local / "agents" / "routing-graph.yaml").is_file():
            return local
    return mounted


class Settings(BaseSettings):
    """Configuracao do `local_chat_gateway`, lida de variaveis de ambiente/.env."""

    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", populate_by_name=True
    )

    gateway_api_key: str = Field(
        default=FORBIDDEN_GATEWAY_API_KEY, alias="GATEWAY_API_KEY"
    )
    gateway_approved_plan_attestations_path: Path | None = Field(
        default=None, alias="GATEWAY_APPROVED_PLAN_ATTESTATIONS_PATH"
    )
    gateway_operator_approval_token: SecretStr | None = Field(
        default=None, alias="GATEWAY_OPERATOR_APPROVAL_TOKEN", exclude=True
    )
    gateway_bind: str = Field(default="127.0.0.1", alias="GATEWAY_BIND")
    gateway_port: int = Field(default=8080, alias="GATEWAY_PORT")
    # Diretorio-pai comum (path do HOST) contendo TODOS os projetos
    # registrados em `projects_local_yaml` -- montado uma unica vez em
    # `/workspaces` (docker-compose.yml). Ver `projects_catalog.py` para a
    # traducao automatica `path_externo` -> path no container. Substitui o
    # antigo `WORKSPACE_PATH` (mount de 1 unico projeto).
    projects_root_path: str | None = Field(default=None, alias="PROJECTS_ROOT_PATH")
    projects_local_yaml: str = Field(
        default="/governance/.github/projects.local.yaml",
        alias="PROJECTS_LOCAL_YAML",
    )
    gateway_permission_mode: PermissionMode = Field(
        default="read_only", alias="GATEWAY_PERMISSION_MODE"
    )
    # A política de leitura e escopo vale em todos os modos. A flag habilita
    # pedidos de escrita sujeitos às guardas do workflow e à revisão do diff.
    gateway_governance_permissions: bool = Field(
        default=False, alias="GATEWAY_GOVERNANCE_PERMISSIONS"
    )
    governance_context_budget_bytes: int = Field(
        default=DEFAULT_GOVERNANCE_CONTEXT_BUDGET_BYTES, gt=0, alias="GATEWAY_GOVERNANCE_CONTEXT_BUDGET_BYTES"
    )
    gov_max_premium_requests: int = Field(default=15, alias="GOV_MAX_PREMIUM_REQUESTS")
    gateway_max_premium_per_day: int = Field(
        default=100, alias="GATEWAY_MAX_PREMIUM_PER_DAY"
    )
    gateway_request_timeout_s: int = Field(
        default=300, alias="GATEWAY_REQUEST_TIMEOUT_S"
    )
    gateway_session_ttl_s: int = Field(default=1800, alias="GATEWAY_SESSION_TTL_S")
    # Retencao automatica do historico de turnos (tabela `turns`, pedido
    # explicito do usuario 2026-10-02): registros com `created_at` mais
    # antigo que N dias sao apagados via `SessionStore.purge_old_turns`,
    # disparado 1 vez no startup do lifespan (`app.py`). Escopo
    # deliberadamente restrito a `turns` -- `sessions`/`checkpoints` ja tem
    # seu proprio ciclo de vida via `gateway_session_ttl_s`.
    gateway_turn_retention_days: int = Field(
        default=30, alias="GATEWAY_TURN_RETENTION_DAYS"
    )
    # Fix 3 (2026-10-04): logging em arquivo aditivo (ver `logging_config.py`)
    # -- gap de observabilidade, logs dependiam 100% do stdout do uvicorn,
    # perdidos ao fechar o terminal/sessao de `dev_watch.py`.
    gateway_log_file: str = Field(
        default=".tmp/gateway.log", alias="GATEWAY_LOG_FILE"
    )
    gateway_log_max_bytes: int = Field(
        default=5_242_880, alias="GATEWAY_LOG_MAX_BYTES"
    )
    gateway_log_backup_count: int = Field(
        default=3, alias="GATEWAY_LOG_BACKUP_COUNT"
    )
    otel_exporter_otlp_endpoint: str | None = Field(
        default=None, alias="OTEL_EXPORTER_OTLP_ENDPOINT"
    )
    copilot_model: str | None = Field(default=None, alias="COPILOT_MODEL")
    copilot_sdk_token_file: str = Field(
        default="./secrets/copilot_token", alias="COPILOT_SDK_TOKEN_FILE"
    )
    gateway_db_path: str = Field(
        default="/app/data/gateway.db", alias="GATEWAY_DB_PATH"
    )
    # Diretorio de trabalho repassado a `client.create_session(working_directory=...)`
    # (sdk_session.stream_chat). Default "/workspaces" preserva o comportamento
    # de producao (bind mount do docker-compose.yml). Bug real corrigido em
    # 2026-10-01: antes este valor era hardcoded direto em `stream_chat()` (sem
    # passar por Settings), entao rodar o gateway fora do Docker (`uvicorn`
    # local, sem o bind mount) sempre falhava no startup da sessao com
    # "session construction failed: Directory does not exist or cannot be
    # accessed: /workspaces". Agora e configuravel via env var para permitir
    # execucao local apontando para um diretorio real do host.
    gateway_workspace_dir: str = Field(
        default="/workspaces", alias="GATEWAY_WORKSPACE_DIR"
    )
    # Caminhos do grafo de roteamento/governanca (Q-02/Q-03 -- ver
    # docs/plans/20261001-feature-development-governance-runner-sdk-integration.md).
    # `governance_graph_path` NAO tem default de producao aqui -- o lifespan
    # de `app.py` falha explicitamente (fail-fast) se nao for informado, pois
    # carregar um grafo valido e pre-requisito obrigatorio de startup do
    # gateway (ver `governance_pipeline.carregar_contexto_governanca`).
    # `governance_schema_path=None` -> usa o schema JSON embutido no pacote
    # `governance_runner.routing` (schema padrao, Q-03), resolvido por
    # `governance_pipeline._resolver_schema_padrao()`.
    governance_graph_path: Path | None = Field(
        default=None, alias="GOVERNANCE_GRAPH_PATH"
    )
    governance_schema_path: Path | None = Field(
        default=None, alias="GOVERNANCE_SCHEMA_PATH"
    )
    # Raiz de `.github/` usada por `governance_pipeline.montar_contexto` para
    # ler persona/nucleo (Addendum 5, bug real de producao 2026-10-01):
    # o default antigo era calculado de `Path(__file__).resolve().parents[4]`,
    # que resolve para o local de INSTALACAO do pacote (`/usr/local/lib/
    # python3.12/site-packages/...` dentro do container Docker) em vez do
    # volume real do repositorio de governanca (`/governance:ro`, montado em
    # `docker-compose.yml`). Default aqui ja aponta para o caminho correto
    # dentro do container -- normalmente nao precisa ser alterado.
    governance_github_dir: Path = Field(
        default_factory=_default_governance_github_dir, alias="GOVERNANCE_GITHUB_DIR"
    )

    @field_validator(
        "governance_graph_path", "governance_schema_path",
        "gateway_approved_plan_attestations_path", "gateway_operator_approval_token",
        mode="before",
    )
    @classmethod
    def _string_vazia_vira_none(cls, valor: object) -> object:
        """Normaliza string vazia (comum em `.env`/docker-compose sem valor) para `None`.

        Pydantic-settings NAO trata `""` como ausencia de valor para campos
        `Path | None` -- `Path("")` resolve para o diretorio atual (`.`), que
        e um valor "configurado" valido do ponto de vista do tipo, mas bypassa
        silenciosamente os fallbacks de fail-fast (Q-02) e schema padrao
        (Q-03), causando `GraphValidationError: Nao foi possivel ler o
        schema '.': [Errno 21] Is a directory` no lifespan do gateway.
        """
        if isinstance(valor, str) and valor.strip() == "":
            return None
        return valor

    @field_validator("governance_github_dir", mode="before")
    @classmethod
    def _github_dir_vazio_usa_default(cls, valor: object) -> object:
        """Normaliza string vazia para o default real (bug real de producao,
        2026-10-01, Addendum 5).

        Diferente de `governance_graph_path`/`governance_schema_path` (campos
        `Path | None`, onde string vazia vira `None`), `governance_github_dir`
        e `Path` simples (nao-Optional) -- string vazia aqui deve reaplicar o
        default real (`/governance/.github`) diretamente, nunca `Path('.')`
        nem `None`.
        """
        if isinstance(valor, str) and valor.strip() == "":
            return _default_governance_github_dir()
        return valor

    # ------------------------------------------------------------------
    # MCP servers (RC2, bugfix 2026-10-02) — lista FECHADA fixada pelo
    # Security Checkpoint: apenas context-mode, tavily, codegraph. Nenhum
    # MCP server adicional e lido de config dinamica/arquivo externo
    # (mitigacao de registro arbitrario de processo). Credenciais (ex.:
    # Tavily) sao lidas EXCLUSIVAMENTE de variavel de ambiente ja existente
    # -- nunca hardcoded/duplicadas aqui (ver mcp_servers_catalog.py).
    # ------------------------------------------------------------------
    mcp_context_mode_enabled: bool = Field(
        default=True, alias="MCP_CONTEXT_MODE_ENABLED"
    )
    mcp_context_mode_command: str = Field(
        default="npx", alias="MCP_CONTEXT_MODE_COMMAND"
    )
    # Bug real investigado (2026-10-04): o default anterior
    # ("-y,@context-mode/mcp-server") usava um nome de pacote FICTICIO
    # (`@context-mode/mcp-server` retorna HTTP 404 no registry do npm --
    # nunca existiu). O nome REAL, confirmado contra `.vscode/mcp.json`
    # (configuracao ja funcional da propria IDE para este mesmo servidor
    # MCP), e simplesmente "context-mode" (sem escopo `@.../`).
    mcp_context_mode_args: str = Field(
        default="-y,context-mode", alias="MCP_CONTEXT_MODE_ARGS"
    )
    mcp_tavily_enabled: bool = Field(default=True, alias="MCP_TAVILY_ENABLED")
    mcp_tavily_api_key: str | None = Field(default=None, alias="TAVILY_API_KEY")
    mcp_codegraph_enabled: bool = Field(default=True, alias="MCP_CODEGRAPH_ENABLED")
    # Bug real investigado (2026-10-04): o default anterior
    # (command="npx", args="-y,@codegraph/mcp-server") tambem usava um
    # pacote FICTICIO (404 no npm) E um mecanismo de invocacao errado --
    # `.vscode/mcp.json` confirma que `codegraph` e um binario CLI
    # instalado diretamente (nao via `npx`), invocado como
    # `codegraph mcp --multi-repo`.
    mcp_codegraph_command: str = Field(
        default="codegraph", alias="MCP_CODEGRAPH_COMMAND"
    )
    mcp_codegraph_args: str = Field(
        default="mcp,--multi-repo", alias="MCP_CODEGRAPH_ARGS"
    )

    @field_validator("mcp_context_mode_args", mode="before")
    @classmethod
    def _mcp_context_mode_args_vazio_usa_default(cls, valor: object) -> object:
        """Paridade com `_github_dir_vazio_usa_default`: string vazia reaplica
        o default real, nunca vira lista vazia apos `.split(",")`."""
        if isinstance(valor, str) and valor.strip() == "":
            return "-y,context-mode"
        return valor

    @field_validator("mcp_codegraph_args", mode="before")
    @classmethod
    def _mcp_codegraph_args_vazio_usa_default(cls, valor: object) -> object:
        if isinstance(valor, str) and valor.strip() == "":
            return "mcp,--multi-repo"
        return valor

    @field_validator("mcp_tavily_api_key", mode="before")
    @classmethod
    def _mcp_tavily_api_key_vazio_vira_none(cls, valor: object) -> object:
        """Nunca hardcoda a key -- string vazia (comum em .env sem valor
        preenchido) vira `None`, disparando o fail-closed de
        `mcp_servers_catalog.construir_mcp_servers` (servidor Tavily
        simplesmente nao e materializado sem credencial real)."""
        if isinstance(valor, str) and valor.strip() == "":
            return None
        return valor

    def validate_startup(self) -> None:
        """Recusa o startup se `gateway_api_key` ainda for o placeholder inseguro.

        Raises:
            InvalidGatewayConfigurationError: Se `gateway_api_key == "change-me"`.
        """
        if self.gateway_api_key == FORBIDDEN_GATEWAY_API_KEY:
            raise InvalidGatewayConfigurationError(
                "GATEWAY_API_KEY nao pode ser 'change-me' — defina um valor "
                "real no .env antes de subir o gateway."
            )


def operator_credential_fingerprint(
    settings: Settings, presented: str | None = None
) -> str | None:
    """Identify the current operator credential without sending its value downstream."""
    configured = settings.gateway_operator_approval_token
    if configured is None:
        return None
    token = configured.get_secret_value()
    if not token or token.strip() != token:
        return None
    try:
        proof = token.encode("utf-8")
        shared_bearer = settings.gateway_api_key.encode("utf-8")
        candidate = proof if presented is None else presented.encode("utf-8")
    except UnicodeError:
        return None
    if hmac.compare_digest(proof, shared_bearer) or not hmac.compare_digest(proof, candidate):
        return None
    return hashlib.sha256(b"gateway-operator-approval\0" + proof).hexdigest()


def get_settings() -> Settings:
    """Factory de `Settings` — ponto unico de override em testes (FastAPI Depends)."""
    return Settings()
