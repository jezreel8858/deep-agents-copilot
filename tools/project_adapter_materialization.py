"""Materializa um adapter local R-043 após a confirmação do fluxo de binding."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import yaml

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)^---[ \t]*\r?$", re.M | re.S)
LOCAL_DIR = Path(".github/instructions/local")


def materialize(
    root: Path, name: str, text: str, *, confirmed: bool, overwrite: bool = False,
) -> dict[str, str]:
    """Grava sob local/ e conserva arquivos existentes por padrão."""
    if not confirmed:
        raise ValueError("confirmação da operação local ausente")
    if not NAME.fullmatch(name):
        raise ValueError("nome precisa ser um slug minúsculo")
    if len(text.splitlines()) > 150:
        raise ValueError("adapter excede o limite de 150 linhas")
    match = FRONTMATTER.match(text)
    fields = yaml.safe_load(match.group(1)) if match else None
    if not isinstance(fields, dict) or not isinstance(fields.get("applyTo"), str) or not fields["applyTo"].strip():
        raise ValueError("frontmatter precisa de applyTo textual e não vazio")

    root = root.resolve()
    if not all((root / path).is_file() for path in (
        ".github/instructions/README.md", ".github/projects.local.yaml.example",
    )):
        raise ValueError("bootstrap de binding R-034 incompleto")
    output = root / LOCAL_DIR
    if output.resolve() != output:
        raise ValueError("diretório local redirecionado")
    dest = output / f"{name}.instructions.md"
    if dest.is_symlink():
        raise ValueError("adapter de destino é um link simbólico")

    output.mkdir(parents=True, exist_ok=True)
    result = {"path": dest.relative_to(root).as_posix(), "status": "SKIPPED"}
    pending = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=output, delete=False,
        ) as stream:
            pending = Path(stream.name)
            stream.write(text)
        if overwrite:
            os.replace(pending, dest)
            result["status"] = "WRITTEN"
        else:
            try:
                # Publish a complete file without replacing a concurrently created adapter.
                os.link(pending, dest)
            except FileExistsError:
                if dest.is_symlink() or not dest.is_file():
                    raise ValueError("destino local não é um arquivo regular") from None
            else:
                result["status"] = "CREATED"
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="slug do projeto")
    parser.add_argument("--confirmed", action="store_true", help="confirmação humana já observada no fluxo")
    parser.add_argument("--overwrite", action="store_true", help="sobrescrita explicitamente autorizada")
    args = parser.parse_args()
    try:
        metadata = materialize(
            Path.cwd(), args.name, sys.stdin.buffer.read().decode("utf-8-sig"),
            confirmed=args.confirmed, overwrite=args.overwrite,
        )
    except (OSError, UnicodeError, ValueError, yaml.YAMLError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=True))
        return 1
    print(json.dumps(metadata, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
