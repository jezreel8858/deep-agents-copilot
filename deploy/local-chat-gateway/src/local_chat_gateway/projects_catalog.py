"""projects_catalog — descoberta automatica de projetos via `projects.local.yaml`.

Le o overlay local de projetos (R-043 -- `path_externo` por projeto,
formato Windows OU POSIX indiferente) e traduz cada path de HOST para o
path correspondente DENTRO do container do gateway.

Premissa de design (documentada explicitamente para o operador local):
TODOS os projetos registrados devem viver sob um UNICO diretorio-pai comum
no host (ex.: `D:\\workspace`), montado UMA UNICA VEZ em `/workspaces` via
`PROJECTS_ROOT_PATH` (`docker-compose.yml`). Com essa convencao, adicionar
um novo projeto ao `projects.local.yaml` (clonado sob o mesmo diretorio-pai
no host) o torna AUTOMATICAMENTE acessivel ao gateway/SDK real -- sem
qualquer edicao de `docker-compose.yml`/`.env`/codigo. Projetos cujo
`path_externo` fique FORA dessa raiz sao ignorados (logados como aviso),
pois nao ha bind mount correspondente dentro do container para eles.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath
from .project_overlay import OverlayError, load_overlay

logger = logging.getLogger(__name__)

_MOUNTPOINT_PADRAO = "/workspaces"


@dataclass(frozen=True)
class ProjetoRegistrado:
    """1 entrada de `projects.local.yaml` traduzida para o container."""

    id: str
    nome: str
    path_container: str
    stack: str | None = None
    module_stacks: tuple[tuple[str, str], ...] = ()
    branch: str | None = None


def _normalizar_para_posix(path_host: str) -> str:
    """Normaliza um path de host (Windows `C:\\...` ou POSIX `/...`) para POSIX.

    Deteccao heuristica: presenca de `\\` OU padrao de drive letter
    (`X:` na 2a posicao) indica path Windows; caso contrario, POSIX.
    """
    parece_windows = "\\" in path_host or (len(path_host) > 1 and path_host[1] == ":")
    if parece_windows:
        return PureWindowsPath(path_host).as_posix()
    return PurePosixPath(path_host).as_posix()


def carregar_projetos(
    *,
    projects_yaml_path: str,
    projects_root_path_host: str | None,
    mountpoint: str = _MOUNTPOINT_PADRAO,
) -> list[ProjetoRegistrado]:
    """Le `projects.local.yaml` e traduz `path_externo` -> path no container.

    Args:
        projects_yaml_path: Caminho (dentro do container) do
            `projects.local.yaml` -- default esperado:
            `/governance/.github/projects.local.yaml` (repositorio de
            governanca inteiro ja montado em `/governance:ro`).
        projects_root_path_host: Valor de `PROJECTS_ROOT_PATH` (path do HOST
            que foi montado em `mountpoint` dentro do container). Se `None`
            ou vazio, retorna lista vazia (nenhum projeto e traduzivel sem
            saber qual diretorio do host corresponde a `mountpoint`).
        mountpoint: Path dentro do container onde `projects_root_path_host`
            foi montado (default `/workspaces`, ver `docker-compose.yml`).

    Returns:
        list[ProjetoRegistrado]: 1 entrada por projeto cujo `path_externo`
        esta contido em `projects_root_path_host` (demais sao ignorados
        com `logger.warning`). Lista vazia se o YAML nao existir/estiver
        malformado ou `projects_root_path_host` nao estiver configurado --
        nunca levanta excecao (chamado no hot-path de cada request de chat).
    """
    if not projects_root_path_host:
        return []

    try:
        dados = load_overlay(Path(projects_yaml_path), skip_incomplete=True)
    except (OSError, OverlayError, UnicodeError):
        logger.warning("projects_local_yaml_indisponivel")
        return []

    raiz_posix = _normalizar_para_posix(projects_root_path_host).rstrip("/")
    mountpoint_normalizado = mountpoint.rstrip("/")
    resultado: list[ProjetoRegistrado] = []

    if not isinstance(dados, dict) or not isinstance(dados.get("projetos", []), list):
        return []
    for projeto in dados.get("projetos", []):
        if not isinstance(projeto, dict):
            continue
        path_externo = projeto.get("path_externo")
        projeto_id = str(projeto.get("id") or "")
        if not path_externo or not projeto_id:
            continue

        path_posix = _normalizar_para_posix(str(path_externo))
        if ".." in PurePosixPath(path_posix).parts:
            continue
        dentro_da_raiz = path_posix == raiz_posix or path_posix.startswith(
            raiz_posix + "/"
        )
        if not dentro_da_raiz:
            logger.warning(
                "projeto_fora_da_raiz_montada: id=%s path_externo=%s "
                "projects_root_path=%s (sem bind mount correspondente)",
                projeto_id,
                path_externo,
                projects_root_path_host,
            )
            continue

        sufixo = path_posix[len(raiz_posix) :].lstrip("/")
        path_container = (
            f"{mountpoint_normalizado}/{sufixo}" if sufixo else mountpoint_normalizado
        )
        target = Path(path_container)
        if target.exists() and not target.resolve().is_relative_to(Path(mountpoint).resolve()):
            continue
        resultado.append(
            ProjetoRegistrado(
                id=projeto_id,
                nome=str(projeto.get("name") or projeto_id),
                path_container=path_container,
                stack=projeto.get("stack") if isinstance(projeto.get("stack"), str) else None,
                module_stacks=_module_stacks(projeto.get("modulos")),
                branch=projeto.get("branch") if isinstance(projeto.get("branch"), str) else None,
            )
        )

    return resultado


def _module_stacks(value: object) -> tuple[tuple[str, str], ...]:
    if not isinstance(value, dict):
        return ()
    return tuple(
        (module, stack)
        for module, stack in value.items()
        if isinstance(module, str) and isinstance(stack, str)
    )


def resolver_vinculo_modulo(
    projetos: list[ProjetoRegistrado], working_directory: str,
) -> tuple[ProjetoRegistrado, Path, str | None] | None:
    """Select the most specific registered root for the configured directory."""
    module = Path(working_directory).resolve()
    candidates = [
        (Path(project.path_container).resolve(), project)
        for project in projetos
        if module.is_relative_to(Path(project.path_container).resolve())
    ]
    if not candidates:
        return None
    depth = max(len(root.parts) for root, _ in candidates)
    nearest = [(root, project) for root, project in candidates if len(root.parts) == depth]
    if len(nearest) != 1:
        raise ValueError("ambiguous_project_binding")
    root, project = nearest[0]
    declared = []
    for relative, stack in project.module_stacks:
        relative_path = Path(relative)
        if relative_path.is_absolute() or ".." in relative_path.parts:
            raise ValueError("invalid_module_binding")
        directory = (root / relative_path).resolve()
        if not directory.is_relative_to(root):
            raise ValueError("invalid_module_binding")
        if module.is_relative_to(directory):
            declared.append((directory, stack))
    if declared:
        depth = max(len(directory.parts) for directory, _ in declared)
        matches = {(directory, stack) for directory, stack in declared if len(directory.parts) == depth}
        if len(matches) != 1:
            raise ValueError("ambiguous_module_binding")
        directory, stack = matches.pop()
        return project, directory, stack
    return project, module, project.stack
