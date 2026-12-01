"""Verifica pré-requisitos locais de execução e emite um recibo JSON somente leitura."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import socket
import sys
from pathlib import Path, PureWindowsPath

EXECUTABLE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def readiness(
    root: Path, *, files: list[str], executables: list[str], ports: list[int],
) -> dict:
    """Valida pré-requisitos declarados sem iniciar serviços ou alterar o workspace."""
    root = root.resolve(strict=True)
    if not root.is_dir() or not (files or executables or ports):
        raise ValueError("informe um diretório e ao menos um pré-requisito")

    for name in files:
        if (
            PureWindowsPath(name).drive or "\\" in name
            or {"", ".", ".."} & set(name.split("/"))
        ):
            raise ValueError("use caminhos POSIX relativos ao módulo")
    if any(not EXECUTABLE.fullmatch(name) for name in executables):
        raise ValueError("informe somente o basename do executável")
    if any(not 1 <= port <= 65535 for port in ports):
        raise ValueError("porta fora do intervalo TCP")

    checks: list[dict] = []
    for name in sorted(set(files)):
        path = (root / name).resolve()
        checks.append({
            "kind": "file", "target": name,
            "ready": path.is_relative_to(root) and path.is_file(),
        })
    for name in sorted(set(executables)):
        checks.append({"kind": "executable", "target": name, "ready": shutil.which(name) is not None})
    for port in sorted(set(ports)):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1.0):
                ready = True
        except OSError:
            ready = False
        checks.append({"kind": "loopback_tcp", "target": port, "ready": ready})
    payload = json.dumps(checks, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "schema_version": 1,
        "checks_sha256": hashlib.sha256(payload).hexdigest(),
        "status": "PASS" if all(check["ready"] for check in checks) else "FAIL",
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--file", action="append", default=[])
    parser.add_argument("--executable", action="append", default=[])
    parser.add_argument("--listen-local", action="append", type=int, default=[])
    args = parser.parse_args()
    try:
        report = readiness(
            args.root, files=args.file, executables=args.executable, ports=args.listen_local,
        )
    except (OSError, RuntimeError, ValueError) as exc:
        report = {"schema_version": 1, "status": "INVALID", "error": str(exc)}
    print(json.dumps(report, ensure_ascii=True))
    return {"PASS": 0, "FAIL": 1, "INVALID": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
