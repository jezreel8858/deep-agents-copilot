"""Leitura de YAMLs de configuracao (somente leitura)."""
from __future__ import annotations
from pathlib import Path
from typing import Any
import yaml
from tools.model_profiles.errors import RefusalError
class UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        keys = set()
        for key_node, _ in node.value:
            key = ("<<" if key_node.tag == "tag:yaml.org,2002:merge"
                   else self.construct_object(key_node, deep=deep))
            try:
                duplicate = key in keys
                keys.add(key)
            except TypeError as exc:
                raise yaml.constructor.ConstructorError(
                    None, None, "chave YAML não é escalar", key_node.start_mark
                ) from exc
            if duplicate:
                raise yaml.constructor.ConstructorError(
                    None, None, f"chave YAML duplicada: {key!r}", key_node.start_mark
                )
        return super().construct_mapping(node, deep=deep)


def load_yaml(path: Path) -> dict[str, Any]:
    try:
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    except (OSError, yaml.YAMLError) as exc:
        raise RefusalError(f"nao foi possivel ler {path.name}: {exc}", "CONFIG") from exc
    if not isinstance(data, dict):
        raise RefusalError(f"{path.name} deve ser um mapeamento YAML", "CONFIG")
    return data
