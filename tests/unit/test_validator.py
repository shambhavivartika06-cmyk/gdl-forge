"""Test structured-predicate rule validator."""

from pathlib import Path

import pytest

from gdl_forge.datamodel.schema import Part
from gdl_forge.validation.validator import (
    RuleValidationError,
    check_part,
    load_rules,
)


def _write_rules(tmp_path: Path, yaml_content: str) -> Path:
    p = tmp_path / "rules.yaml"
    p.write_text(yaml_content, encoding="utf-8")
    return p


def test_passing_rule(tmp_path: Path) -> None:
    rules = load_rules(_write_rules(tmp_path, """\
rules:
  - id: liegend-max-45
    when:
      all:
        - field: einbaulage
          equals: liegend
        - field: typ
          equals: Bogen
    assert:
      field: winkel
      lte: 45
    norm: "DIN 1986-100"
    level: error
"""))
    part = Part(system="HT", typ="Bogen", winkel=45, einbaulage="liegend")
    assert check_part(part, rules) == []


def test_failing_rule_returns_violation(tmp_path: Path) -> None:
    rules = load_rules(_write_rules(tmp_path, """\
rules:
  - id: liegend-max-45
    when:
      all:
        - field: einbaulage
          equals: liegend
    assert:
      field: winkel
      lte: 45
    norm: "DIN 1986-100"
    level: error
"""))
    part = Part(system="HT", typ="Bogen", winkel=87, einbaulage="liegend")
    violations = check_part(part, rules)
    assert len(violations) == 1
    assert violations[0].rule_id == "liegend-max-45"


def test_when_false_skips(tmp_path: Path) -> None:
    rules = load_rules(_write_rules(tmp_path, """\
rules:
  - id: fall-only
    when:
      field: einbaulage
      equals: fallend
    assert:
      field: winkel
      gte: 87
    norm: "DIN"
    level: error
"""))
    part = Part(system="HT", typ="Bogen", winkel=45, einbaulage="liegend")
    assert check_part(part, rules) == []


def test_unknown_operator_errors(tmp_path: Path) -> None:
    with pytest.raises(RuleValidationError, match="operator"):
        load_rules(_write_rules(tmp_path, """\
rules:
  - id: bad
    when:
      field: winkel
      approximately: 45
    assert:
      field: winkel
      lte: 45
    norm: "x"
    level: error
"""))


def test_warning_level(tmp_path: Path) -> None:
    rules = load_rules(_write_rules(tmp_path, """\
rules:
  - id: soft
    when:
      field: winkel
      is_null: false
    assert:
      field: winkel
      gt: 0
    norm: "internal"
    level: warning
"""))
    part = Part(system="HT", typ="Bogen", winkel=0)
    violations = check_part(part, rules)
    assert len(violations) == 1
    assert violations[0].level == "warning"


def test_in_operator(tmp_path: Path) -> None:
    rules = load_rules(_write_rules(tmp_path, """\
rules:
  - id: valid-angles
    when:
      field: typ
      equals: Bogen
    assert:
      field: winkel
      in: [15, 30, 45, 67, 87, 88]
    norm: "market"
    level: error
"""))
    ok = Part(system="HT", typ="Bogen", winkel=45)
    bad = Part(system="HT", typ="Bogen", winkel=50)
    assert check_part(ok, rules) == []
    assert len(check_part(bad, rules)) == 1
