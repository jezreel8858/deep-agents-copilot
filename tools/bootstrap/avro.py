"""Directional Avro writer/reader checks for locally declared schemas."""

PRIMITIVES = {"null", "boolean", "int", "long", "float", "double", "bytes", "string"}
PROMOTIONS = {
    "int": {"long", "float", "double"}, "long": {"float", "double"}, "float": {"double"},
    "string": {"bytes"}, "bytes": {"string"},
}
COMPOUND = {"record", "enum", "fixed", "array", "map"}


def combine(results):
    return False if False in results else None if None in results else True


def reader_can_read(writer, reader, depth=0):
    if depth > 32:
        return None
    if isinstance(writer, list):
        return combine([reader_can_read(option, reader, depth + 1) for option in writer]) if writer else None
    if isinstance(reader, list):
        options = [reader_can_read(writer, option, depth + 1) for option in reader]
        return True if True in options else None if None in options or not options else False
    writer = {"type": writer} if isinstance(writer, str) else writer
    reader = {"type": reader} if isinstance(reader, str) else reader
    if not isinstance(writer, dict) or not isinstance(reader, dict):
        return None
    w, r = writer.get("type"), reader.get("type")
    if not isinstance(w, str) or not isinstance(r, str):
        return None
    if w not in PRIMITIVES | COMPOUND or r not in PRIMITIVES | COMPOUND:
        # Named references require a full Avro resolver.
        return None
    if writer.get("logicalType") != reader.get("logicalType"):
        return None
    if writer.get("logicalType") and any(writer.get(key) != reader.get(key) for key in ("scale", "precision")):
        return False if writer.get("logicalType") == "decimal" else None
    if w != r:
        return r in PROMOTIONS.get(w, set())
    if w in PRIMITIVES:
        return True
    if w in ("array", "map"):
        item = "items" if w == "array" else "values"
        return reader_can_read(writer.get(item), reader.get(item), depth + 1)
    if "namespace" in writer or "namespace" in reader or "." in str(writer.get("name")) or "." in str(reader.get("name")):
        if writer.get("namespace") != reader.get("namespace"):
            return None
    wn, rn = writer.get("name"), reader.get("name")
    aliases = reader.get("aliases", [])
    if not isinstance(wn, str) or not isinstance(rn, str) or not isinstance(aliases, list):
        return None
    if wn != rn and wn not in aliases:
        return False
    if w == "fixed":
        sizes = [writer.get("size"), reader.get("size")]
        return sizes[0] == sizes[1] if all(type(size) is int and size > 0 for size in sizes) else None
    if w == "enum":
        a, b = writer.get("symbols"), reader.get("symbols")
        if not all(isinstance(group, list) and group and all(isinstance(symbol, str) for symbol in group) for group in (a, b)):
            return None
        return set(a) <= set(b) or reader.get("default") in b
    produced, consumed = writer.get("fields"), reader.get("fields")
    if not all(isinstance(group, list) and all(isinstance(field, dict) and isinstance(field.get("name"), str)
                                               for field in group) for group in (produced, consumed)):
        return None
    previous = {field["name"]: field["type"] for field in produced if "type" in field}
    if len(previous) != len(produced) or len({field["name"] for field in consumed}) != len(consumed):
        return None
    outcomes = []
    for field in consumed:
        aliases = field.get("aliases", [])
        if not isinstance(aliases, list) or not all(isinstance(alias, str) for alias in aliases):
            return None
        matches = [name for name in previous if name == field["name"] or name in aliases]
        if len(matches) > 1:
            return None
        if not matches:
            outcomes.append("default" in field)
        else:
            outcomes.append(reader_can_read(previous[matches[0]], field.get("type"), depth + 1))
    return combine(outcomes)
