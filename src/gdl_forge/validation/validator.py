"""Structured-predicate rule validator.

A rule has a ``when`` predicate (gate) and an ``assert`` predicate (must hold).
Predicates are either:
- **Leaf**: ``{field: <name>, <op>: <value>}`` where op is one of:
  equals, not_equals, lt, lte, gt, gte, in, not_in, is_null
- **Combinator**: ``{all: [preds]}``, ``{any: [preds]}``, ``{not: pred}``

No string expressions are parsed or executed; all logic is data.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from gdl_forge.datamodel.schema import Part


class RuleValidationError(RuntimeError):
    pass


LEAF_OPERATORS = {
    "equals", "eq",
    "not_equals", "neq",
    "lt", "lte", "gt", "gte",
    "in", "not_in",
    "is_null",
}


@dataclass(frozen=True)
class Rule:
    id: str
    when: dict
    assertion: dict
    norm: str
    level: str


@dataclass(frozen=True)
class RuleViolation:
    rule_id: str
    level: str
    norm: str
    part: Part
    message: str


def _validate_predicate(pred: Any, path: str = "") -> None:
    """Raise if predicate dict isn't well-formed."""
    if not isinstance(pred, dict):
        raise RuleValidationError(f"{path}: predicate must be a mapping, got {type(pred).__name__}")
    if "all" in pred or "any" in pred:
        key = "all" if "all" in pred else "any"
        children = pred[key]
        if not isinstance(children, list):
            raise RuleValidationError(f"{path}.{key}: must be a list")
        for i, child in enumerate(children):
            _validate_predicate(child, f"{path}.{key}[{i}]")
        return
    if "not" in pred:
        _validate_predicate(pred["not"], f"{path}.not")
        return
    if "field" in pred:
        ops = [k for k in pred if k != "field"]
        if len(ops) != 1:
            raise RuleValidationError(
                f"{path}: leaf predicate must have exactly one operator besides 'field', "
                f"got: {ops}"
            )
        op = ops[0]
        if op not in LEAF_OPERATORS:
            raise RuleValidationError(f"{path}: unknown operator '{op}'")
        return
    raise RuleValidationError(f"{path}: predicate must contain 'field', 'all', 'any', or 'not'")


def load_rules(rules_path: Path) -> list[Rule]:
    with open(rules_path, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    rules: list[Rule] = []
    for i, item in enumerate(raw.get("rules", [])):
        path = f"rules[{i}]"
        if "when" not in item or "assert" not in item:
            raise RuleValidationError(f"{path}: missing 'when' or 'assert'")
        _validate_predicate(item["when"], f"{path}.when")
        _validate_predicate(item["assert"], f"{path}.assert")
        rules.append(
            Rule(
                id=item.get("id", f"rule_{i}"),
                when=item["when"],
                assertion=item["assert"],
                norm=item.get("norm", ""),
                level=item.get("level", "error"),
            )
        )
    return rules


def _check_predicate(pred: dict, variables: dict[str, Any]) -> bool:
    if "all" in pred:
        return all(_check_predicate(c, variables) for c in pred["all"])
    if "any" in pred:
        return any(_check_predicate(c, variables) for c in pred["any"])
    if "not" in pred:
        return not _check_predicate(pred["not"], variables)

    field = pred["field"]
    value = variables.get(field)

    if "is_null" in pred:
        return (value is None) == bool(pred["is_null"])
    if "equals" in pred or "eq" in pred:
        target = pred.get("equals", pred.get("eq"))
        return value == target
    if "not_equals" in pred or "neq" in pred:
        target = pred.get("not_equals", pred.get("neq"))
        return value != target
    if "lt" in pred:
        return value is not None and value < pred["lt"]
    if "lte" in pred:
        return value is not None and value <= pred["lte"]
    if "gt" in pred:
        return value is not None and value > pred["gt"]
    if "gte" in pred:
        return value is not None and value >= pred["gte"]
    if "in" in pred:
        return value in pred["in"]
    if "not_in" in pred:
        return value not in pred["not_in"]

    return False


def _part_vars(part: Part) -> dict[str, Any]:
    return {
        "system": part.system,
        "typ": part.typ,
        "dn_haupt": part.dn_haupt,
        "dn_abzweig": part.dn_abzweig,
        "winkel": part.winkel,
        "laenge_mm": part.laenge_mm,
        "sohle": part.sohle,
        "einbaulage": part.einbaulage,
        "norm_ref": part.norm_ref,
    }


def check_part(part: Part, rules: list[Rule]) -> list[RuleViolation]:
    variables = _part_vars(part)
    violations: list[RuleViolation] = []
    for rule in rules:
        if not _check_predicate(rule.when, variables):
            continue
        if _check_predicate(rule.assertion, variables):
            continue
        violations.append(
            RuleViolation(
                rule_id=rule.id,
                level=rule.level,
                norm=rule.norm,
                part=part,
                message=f"{rule.id} [{rule.norm}]",
            )
        )
    return violations
