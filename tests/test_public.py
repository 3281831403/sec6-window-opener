"""Public smoke tests for opener decisions."""

from __future__ import annotations

from openerx import opener_decision, parse_rel


def test_rel_tokens_are_folded() -> None:
    assert parse_rel("NOOPENER Noreferrer") == ("noopener", "noreferrer")


def test_rel_noopener_blocks_the_opener() -> None:
    result = opener_decision({"rel": "noopener noreferrer", "target": "_blank"})
    assert result["opener"] is False
    assert result["referrer"] is False
    assert result["codes"] == []


def test_numeric_feature_values_are_booleans() -> None:
    result = opener_decision({"features": "noopener=1", "target": "_blank"})
    assert result["opener"] is False
    assert result["referrer"] is True


def test_blank_target_case_is_folded() -> None:
    result = opener_decision({"target": "_BLANK"})
    assert result["codes"] == ["blank-opener-risk", "referrer-leak"]


def test_coop_severs_the_opener() -> None:
    result = opener_decision({"target": "_self", "coop": "same-origin"})
    assert result["opener"] is False
    assert result["codes"] == ["coop-severs-opener"]