#!/usr/bin/env python3
"""Lightweight JSON Schema subset used by AutoTouch Skill validate."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

SCHEMA_DIR = Path(__file__).resolve().parents[1] / "schemas"
MAX_ERRORS = 40


def load_schema(name: str) -> dict[str, Any]:
    path = SCHEMA_DIR / name
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{name} must be object")
    return data


def validate_schema(instance: Any, schema: dict[str, Any], path: str) -> list[str]:
    errors: list[str] = []
    _validate(instance, schema, schema, path, errors)
    return errors[:MAX_ERRORS]


def _validate(
    instance: Any,
    schema: Any,
    root: dict[str, Any],
    path: str,
    errors: list[str],
) -> None:
    if len(errors) >= MAX_ERRORS:
        return
    if schema is True:
        return
    if schema is False:
        errors.append(f"{path}: schema rejected value")
        return
    if not isinstance(schema, dict):
        errors.append(f"{path}: invalid schema node")
        return

    if "$ref" in schema:
        resolved = _resolve_ref(str(schema["$ref"]), root)
        _validate(instance, resolved, root, path, errors)
        extras = {k: v for k, v in schema.items() if k != "$ref"}
        if extras:
            _validate(instance, extras, root, path, errors)
        return

    if "allOf" in schema:
        for sub in schema["allOf"]:
            _validate(instance, sub, root, path, errors)
    if "anyOf" in schema:
        _any_of(instance, schema["anyOf"], root, path, errors)
    if "oneOf" in schema:
        _one_of(instance, schema["oneOf"], root, path, errors)
    if "not" in schema:
        nested: list[str] = []
        _validate(instance, schema["not"], root, path, nested)
        if not nested:
            errors.append(f"{path}: must not match forbidden schema")
    if "if" in schema:
        nested_if: list[str] = []
        _validate(instance, schema["if"], root, path, nested_if)
        if not nested_if:
            if "then" in schema:
                _validate(instance, schema["then"], root, path, errors)
        elif "else" in schema:
            _validate(instance, schema["else"], root, path, errors)

    expected_type = schema.get("type")
    if expected_type is not None and not _type_ok(instance, expected_type):
        errors.append(f"{path}: expected type {expected_type}, got {_type_name(instance)}")
        return

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: must equal {schema['const']!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: must be one of {schema['enum']}")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < int(schema["minLength"]):
            errors.append(f"{path}: shorter than minLength {schema['minLength']}")
        pattern = schema.get("pattern")
        if isinstance(pattern, str) and re.search(pattern, instance) is None:
            errors.append(f"{path}: does not match pattern {pattern}")

    if _is_number(instance):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: must be >= {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: must be <= {schema['maximum']}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < int(schema["minItems"]):
            errors.append(f"{path}: fewer than minItems {schema['minItems']}")
        if "maxItems" in schema and len(instance) > int(schema["maxItems"]):
            errors.append(f"{path}: more than maxItems {schema['maxItems']}")
        item_schema = schema.get("items")
        if item_schema is not None:
            for idx, item in enumerate(instance):
                _validate(item, item_schema, root, f"{path}[{idx}]", errors)

    if isinstance(instance, dict):
        if "minProperties" in schema and len(instance) < int(schema["minProperties"]):
            errors.append(f"{path}: fewer than minProperties {schema['minProperties']}")
        required = schema.get("required")
        if isinstance(required, list):
            for key in required:
                if key not in instance:
                    errors.append(f"{path}: missing required field {key}")
        properties = schema.get("properties") if isinstance(schema.get("properties"), dict) else {}
        additional = schema.get("additionalProperties", True)
        for key, value in instance.items():
            child = f"{path}.{key}" if path else key
            if key in properties:
                _validate(value, properties[key], root, child, errors)
            elif additional is False:
                errors.append(f"{child}: unknown field")
            elif isinstance(additional, dict):
                _validate(value, additional, root, child, errors)


def _any_of(
    instance: Any,
    options: list[Any],
    root: dict[str, Any],
    path: str,
    errors: list[str],
) -> None:
    collected: list[list[str]] = []
    for sub in options:
        nested: list[str] = []
        _validate(instance, sub, root, path, nested)
        if not nested:
            return
        collected.append(nested)
    best = min(collected, key=len) if collected else [f"{path}: matches no anyOf branch"]
    errors.extend(best[:3] or [f"{path}: matches no anyOf branch"])


def _one_of(
    instance: Any,
    options: list[Any],
    root: dict[str, Any],
    path: str,
    errors: list[str],
) -> None:
    matches = 0
    collected: list[tuple[Any, list[str]]] = []
    for sub in options:
        nested: list[str] = []
        _validate(instance, sub, root, path, nested)
        collected.append((sub, nested))
        if not nested:
            matches += 1
    if matches == 1:
        return
    if matches > 1:
        errors.append(f"{path}: matches {matches} oneOf branches")
        return
    chosen = _pick_one_of(instance, collected, root)
    if chosen:
        errors.extend(chosen[:6])
    else:
        errors.append(f"{path}: matches no oneOf branch")


def _pick_one_of(
    instance: Any,
    collected: list[tuple[Any, list[str]]],
    root: dict[str, Any],
) -> list[str]:
    if isinstance(instance, dict):
        action_type = instance.get("actionType")
        item_type = instance.get("itemType")
        for sub, nested in collected:
            resolved = _deref(sub, root)
            if not isinstance(resolved, dict):
                continue
            props = resolved.get("properties") if isinstance(resolved.get("properties"), dict) else {}
            action_schema = _deref(props.get("actionType"), root) if props else None
            item_schema = _deref(props.get("itemType"), root) if props else None
            if isinstance(action_schema, dict) and action_schema.get("const") == action_type:
                return nested
            if isinstance(item_schema, dict) and item_schema.get("const") == item_type == "group":
                return nested
    if collected:
        return min((item[1] for item in collected), key=len)
    return []


def _deref(schema: Any, root: dict[str, Any]) -> Any:
    seen: set[str] = set()
    current = schema
    while isinstance(current, dict) and "$ref" in current:
        ref = str(current["$ref"])
        if ref in seen:
            break
        seen.add(ref)
        current = _resolve_ref(ref, root)
    return current


def _resolve_ref(ref: str, root: dict[str, Any]) -> Any:
    if not ref.startswith("#/"):
        raise ValueError(f"unsupported $ref: {ref}")
    node: Any = root
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            raise ValueError(f"unresolved $ref: {ref}")
        node = node[part]
    return node


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _type_ok(value: Any, expected: Any) -> bool:
    if isinstance(expected, list):
        return any(_type_ok(value, item) for item in expected)
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return _is_number(value)
    if expected == "null":
        return value is None
    return True


def _type_name(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__
