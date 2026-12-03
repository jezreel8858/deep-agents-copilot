#!/usr/bin/env python3
"""
Módulo de Ingestão de Contratos de API (OpenAPI, Swagger, AsyncAPI)
==================================================================
Lê especificações OpenAPI (3.0/3.1), Swagger 2.0 e AsyncAPI (2.x/3.x)
em formato JSON ou YAML, correlaciona rotas e chamadas cross-repo automaticamente
e classifica a compatibilidade de contratos (COMPATIBLE / BREAKING / UNVERIFIED).
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from urllib.parse import urlsplit

import yaml


def valid_route(value: object) -> bool:
    return isinstance(value, str) and value.startswith("/") and len(value) <= 2048 and not any(
        char.isspace() or char in ('"', "'", '<', '>', '\\') for char in value
    )


def normalize_route_path(path_str: str) -> str:
    """Normaliza caminhos de rotas substituindo parâmetros por wildcard padronizado.
    Exemplos:
      /v1/usuarios/{id} -> /v1/usuarios/*
      /v1/usuarios/:id  -> /v1/usuarios/*
      /v1/usuarios/${id} -> /v1/usuarios/*
    """
    if not path_str:
        return ""
    cleaned = path_str.strip().split("?")[0]
    # Substitui template literals ${param} primeiro
    cleaned = re.sub(r'\$\{[^}]+\}', '*', cleaned)
    # Substitui {param} de OpenAPI
    cleaned = re.sub(r'\{[^}]+\}', '*', cleaned)
    # Substitui :param do Express/NestJS
    cleaned = re.sub(r':[\w]+', '*', cleaned)
    # Remove barras duplicadas e barra final
    cleaned = re.sub(r'/+', '/', cleaned).rstrip("/")
    return cleaned if cleaned else "/"


class OpenApiParser:
    """Parser de especificações OpenAPI 3.x e Swagger 2.0."""

    @staticmethod
    def parse_spec_file(file_path: Path) -> List[Dict[str, Any]]:
        """Lê arquivo OpenAPI/Swagger e extrai lista de endpoints e schemas."""
        if not file_path.exists():
            return []

        data = {}
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                if file_path.suffix.lower() in (".yaml", ".yml"):
                    data = yaml.safe_load(content) or {}
                else:
                    data = json.loads(content)
        except (OSError, UnicodeError, ValueError):
            return []
        except yaml.YAMLError:
            return []

        if not isinstance(data, dict) or not isinstance(data.get("paths"), dict):
            return []

        endpoints = []
        paths = data["paths"]
        base_path = data.get("basePath", "")
        if not isinstance(base_path, str):
            base_path = ""
        servers = data.get("servers", [])
        server_prefix = ""
        if isinstance(servers, list) and servers and isinstance(servers[0], dict):
            server_url = servers[0].get("url")
            if isinstance(server_url, str):
                try:
                    server_prefix = urlsplit(server_url).path.rstrip("/")
                except ValueError:
                    pass

        for raw_path, path_item in paths.items():
            if not valid_route(raw_path) or not isinstance(path_item, dict):
                continue
            full_path = (server_prefix or base_path) + raw_path
            if not valid_route(full_path):
                continue
            norm_path = normalize_route_path(full_path)

            for method in ("get", "post", "put", "delete", "patch", "options", "head"):
                if method in path_item and isinstance(path_item[method], dict):
                    op = path_item[method]
                    endpoints.append({
                        "method": method.upper(),
                        "raw_path": full_path,
                        "normalized_path": norm_path,
                        "operation_id": op.get("operationId", ""),
                        "summary": op.get("summary", ""),
                        "description": op.get("description", ""),
                        "tags": op.get("tags", []),
                        "parameters": op.get("parameters", []),
                        "request_body": op.get("requestBody", {}),
                        "responses": op.get("responses", {}),
                        "spec_file": str(file_path)
                    })

        return endpoints


class AsyncApiParser:
    """Parser de especificações AsyncAPI 2.x/3.x para tópicos e mensageria (RabbitMQ, Kafka)."""

    @staticmethod
    def parse_spec_file(file_path: Path) -> List[Dict[str, Any]]:
        """Lê arquivo AsyncAPI e extrai canais, operações e schemas de mensagens."""
        if not file_path.exists():
            return []

        data = {}
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                if file_path.suffix.lower() in (".yaml", ".yml"):
                    try:
                        import yaml
                        data = yaml.safe_load(content) or {}
                    except ImportError:
                        return []
                else:
                    data = json.loads(content)
        except Exception as e:
            print(f"[WARN] Erro ao carregar especificação AsyncAPI '{file_path}': {e}")
            return []

        channels_list = []
        channels = data.get("channels", {})
        for channel_name, channel_item in channels.items():
            if not isinstance(channel_item, dict):
                continue
            publish_op = channel_item.get("publish") or channel_item.get("pub")
            subscribe_op = channel_item.get("subscribe") or channel_item.get("sub")

            if publish_op:
                channels_list.append({
                    "type": "asyncapi_publish",
                    "channel": channel_name,
                    "operation_id": publish_op.get("operationId", ""),
                    "summary": publish_op.get("summary", ""),
                    "message": publish_op.get("message", {}),
                    "spec_file": str(file_path)
                })
            if subscribe_op:
                channels_list.append({
                    "type": "asyncapi_subscribe",
                    "channel": channel_name,
                    "operation_id": subscribe_op.get("operationId", ""),
                    "summary": subscribe_op.get("summary", ""),
                    "message": subscribe_op.get("message", {}),
                    "spec_file": str(file_path)
                })

        return channels_list


EXCLUDED_SCAN_DIRS = frozenset({
    "node_modules", ".git", "dist", "build", "target", ".angular",
    ".gradle", ".idea", ".vscode", "venv", ".venv", "__pycache__",
    "coverage", ".next", ".nuxt", "bin", "obj", ".turbo",
    "android", "ios", "tmp", ".codegraph"
})


class ContractCorrelator:
    """Correlaciona endpoints expostos e clientes consumidores cross-repo."""

    @staticmethod
    def extract_http_calls_from_source(source_dir: Path) -> List[Dict[str, Any]]:
        """Varre arquivos de código do projeto em busca de endpoints chamados via HTTP Client."""
        calls = []
        if not source_dir.exists():
            return calls

        http_methods = re.compile(
            r"""\b(?:[\w.]*(?:http(?:Client|Service)?|axios|restTemplate|webClient))\."""
            r"""(?P<method>getForObject|postForObject|get|post|put|delete|patch|head|options)"""
            r"""\s*(?:<[^>]+>)?\s*\(\s*["'\x60](?P<route>[^"'\x60]+)["'\x60]""",
            re.IGNORECASE,
        )
        feign_methods = re.compile(
            r"""@(?P<method>Get|Post|Put|Delete|Patch)Mapping\s*\("""
            r"""\s*(?:(?:value|path)\s*=\s*)?["'](?P<route>[^"']+)["']""",
            re.IGNORECASE,
        )
        exchange_methods = re.compile(
            r"""\brestTemplate\.exchange\(\s*["'](?P<route>[^"']+)["']"""
            r"""\s*,\s*HttpMethod\.(?P<method>GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\b"""
        )

        confined_root = source_dir.resolve()
        for root, dirs, files in os.walk(source_dir):
            dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_SCAN_DIRS and not d.startswith("."))
            for file in sorted(files):
                if file.endswith((".ts", ".js", ".java", ".py")):
                    file_path = Path(root) / file
                    try:
                        if file_path.is_symlink() or not file_path.resolve().is_relative_to(confined_root):
                            continue
                        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                            content = f.read()

                        # Filtro rápido em memória para evitar regex se não houver termos relevantes
                        if not any(k in content for k in ("http", "fetch", "get", "post", "put", "delete", "patch", "Url", "url", "Mapping", "exchange")):
                            continue

                        patterns = [http_methods, exchange_methods]
                        feign_url = ""
                        annotation = re.search(r"@FeignClient\s*\(([^)]*)\)", content)
                        if file_path.suffix == ".java" and annotation:
                            patterns.append(feign_methods)
                            url = re.search(r"""\burl\s*=\s*["'](https?://[^"']+)["']""", annotation[1])
                            if url:
                                feign_url = url[1].rstrip("/")
                        for pattern in patterns:
                            for match in pattern.finditer(content):
                                route = match["route"]
                                if pattern == feign_methods and route.startswith("/"):
                                    route = feign_url + route
                                if not route.startswith(("/", "https://", "http://")) or route.startswith("//"):
                                    continue
                                try:
                                    parsed = urlsplit(route)
                                    parsed.port
                                except ValueError:
                                    continue
                                # URLs que interpolam a origem exigem evid?ncia de destino.
                                if parsed.netloc and ("$" in parsed.netloc or not parsed.hostname or parsed.username is not None):
                                    continue
                                if not valid_route(parsed.path or "/"):
                                    continue
                                verb = match["method"].upper().removesuffix("FOROBJECT")
                                calls.append({
                                    "verb": verb,
                                    "origin": f"{parsed.scheme}://{parsed.netloc.lower()}" if parsed.netloc else None,
                                    "raw_route": parsed.path,
                                    "normalized_route": normalize_route_path(parsed.path),
                                    "file": str(file_path),
                                    "line": content.count("\n", 0, match.start()) + 1,
                                    "symbol": file_path.stem,
                                })
                    except OSError:
                        continue

        return calls

    @staticmethod
    def extract_server_endpoints_from_source(source_dir: Path) -> List[Dict[str, Any]]:
        """Varre Controllers e Resources backend em busca de rotas expostas."""
        endpoints = []
        if not source_dir.exists():
            return endpoints

        # Padrões Spring Boot / Express / NestJS / FastAPI
        spring_class_mapping = re.compile(r"""@RequestMapping\s*\(\s*(?:value\s*=\s*)?["']([^"']+)["']""", re.IGNORECASE)
        spring_method_mapping = re.compile(r"""@(GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping)(?:\s*\(\s*(?:(?:value|path)\s*=\s*)?["']([^"']*)["']\s*\))?""", re.IGNORECASE)

        confined_root = source_dir.resolve()
        for root, dirs, files in os.walk(source_dir):
            dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_SCAN_DIRS and not d.startswith("."))
            for file in sorted(files):
                if file.endswith((".java", ".ts", ".py", ".js")):
                    file_path = Path(root) / file
                    try:
                        if file_path.is_symlink() or not file_path.resolve().is_relative_to(confined_root):
                            continue
                        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                            content = f.read()

                        # Filtro rápido para ignorar arquivos que não definem mappings
                        if "@FeignClient" in content or not re.search(r"@(?:RestController|Controller|RequestMapping)\b", content):
                            continue

                        class_prefix = ""
                        c_match = spring_class_mapping.search(content)
                        if c_match:
                            class_prefix = c_match.group(1)

                        for m_match in spring_method_mapping.finditer(content):
                            http_verb = m_match.group(1).replace("Mapping", "").upper()
                            m_path = m_match.group(2) or ""
                            full_route = (class_prefix + ("/" if not class_prefix.endswith("/") and not m_path.startswith("/") and m_path else "") + m_path).rstrip("/")
                            if not valid_route(full_route or "/"):
                                continue
                            norm = normalize_route_path(full_route)
                            endpoints.append({
                                "verb": http_verb,
                                "raw_route": full_route,
                                "normalized_route": norm,
                                "file": str(file_path),
                                "line": content.count("\n", 0, m_match.start()) + 1,
                                "symbol": file_path.stem
                            })
                    except (OSError, ValueError):
                        continue

        return endpoints

    @staticmethod
    def correlate_projects(
        projects_cfg: List[Dict[str, Any]],
        openapi_specs: Optional[List[Any]] = None,
        max_workers: Optional[int] = None,
        *, include_candidates: bool = False,
    ) -> List[Dict[str, Any]]:
        """Correlaciona chamadores e provedores entre projetos e gera a lista de pontes automáticas."""
        from collections import defaultdict
        from concurrent.futures import ThreadPoolExecutor

        bridges = []
        project_servers = {}
        project_clients = {}

        # 1. Extração concorrente de endpoints e chamadas clientes por projeto (I/O paralelo)
        def _extract_project(p: Dict[str, Any]) -> Tuple[str, List[Dict[str, Any]], List[Dict[str, Any]]]:
            p_id = p["name"]
            if "observations" in p:
                observed = p["observations"]
                return p_id, observed["endpoints"], observed["calls"]
            p_path = Path(p["path"]) if p.get("path") else None
            endpoints = []
            calls = []
            if p_path and p_path.is_dir():
                endpoints = ContractCorrelator.extract_server_endpoints_from_source(p_path)
                calls = ContractCorrelator.extract_http_calls_from_source(p_path)
            return p_id, endpoints, calls

        workers = max_workers or min(32, (os.cpu_count() or 4) * 2)
        with ThreadPoolExecutor(max_workers=workers) as executor:
            for p_id, endpoints, calls in executor.map(_extract_project, projects_cfg):
                if endpoints:
                    project_servers[p_id] = endpoints
                if calls:
                    project_clients[p_id] = calls

        if openapi_specs:
            for spec_file in openapi_specs:
                spec_path = Path(spec_file).resolve()
                owners = [
                    p["name"] for p in projects_cfg
                    if p.get("path") and spec_path.is_relative_to(Path(p["path"]).resolve())
                ]
                if len(owners) != 1:
                    continue
                for operation in OpenApiParser.parse_spec_file(spec_path):
                    project_servers.setdefault(owners[0], []).append({
                        "verb": operation["method"],
                        "raw_route": operation["raw_path"],
                        "normalized_route": operation["normalized_path"],
                        "file": str(spec_path),
                        "symbol": operation.get("operation_id") or "OpenAPIEndpoint",
                    })

        origins = {p["name"]: p.get("origins", []) for p in projects_cfg}
        rewrites = defaultdict(list)
        for project in projects_cfg:
            for rule in project.get("http_rewrites", []):
                rewrites[rule["origin"]].append((project["name"], rule))
        endpoints_by_operation = defaultdict(lambda: defaultdict(list))
        for project, endpoints in project_servers.items():
            for endpoint in endpoints:
                operation = (endpoint["verb"], endpoint["normalized_route"])
                endpoints_by_operation[operation][project].append(endpoint)

        for consumer, calls in project_clients.items():
            for call in calls:
                operation = (call["verb"], call["normalized_route"])
                providers = {
                    project: [(ep, "direct") for ep in endpoints]
                    for project, endpoints in endpoints_by_operation.get(operation, {}).items()
                    if call["origin"] is None or call["origin"] in origins[project]
                }
                for project, rule in rewrites.get(call["origin"], []):
                    prefix = rule["external_prefix"]
                    path = call["normalized_route"]
                    if path != prefix and not path.startswith(prefix + "/"):
                        continue
                    mapped = rule["service_prefix"] + path[len(prefix):] or "/"
                    rewritten = endpoints_by_operation.get((call["verb"], mapped), {}).get(project, [])
                    choices = providers.setdefault(project, []) if rewritten else []
                    for endpoint in rewritten:
                        if all(existing != endpoint for existing, _ in choices):
                            choices.append((endpoint, "gateway"))
                ambiguous = len(providers) > 1
                if ambiguous and not include_candidates:
                    continue
                for provider, endpoints in providers.items():
                    if provider == consumer:
                        continue
                    concrete = [(ep, routing) for ep, routing in endpoints if ep.get("line")]
                    choices = concrete or endpoints
                    if len(choices) > 1 and not include_candidates:
                        continue
                    for endpoint, routing in choices:
                        observation = "candidate"
                        if ambiguous or len(choices) > 1:
                            observation = "ambiguous"
                        elif call["origin"] is not None:
                            observation = "confirmed"
                        bridges.append({
                            "src_proj": consumer,
                            "src_symbol": call["symbol"],
                            "tgt_proj": provider,
                            "tgt_symbol": endpoint["symbol"],
                            "method": call["verb"],
                            "route": call["normalized_route"],
                            "origin": call["origin"],
                            "observation": observation,
                            "routing": routing,
                            "label": f"{call['verb']}: {endpoint['raw_route']}",
                            "description": f"Call in {Path(call['file']).name}:{call['line']} to {Path(endpoint['file']).name}",
                            "protocol": "HTTP REST",
                            "status": "UNVERIFIED",
                            "auto_detected": True,
                            "evidence": [
                                {"kind": "call", "file": call["file"], "line": call["line"]},
                                {"kind": "endpoint", "file": endpoint["file"], "line": endpoint.get("line")},
                            ],
                        })

        return bridges
