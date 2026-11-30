"""Audit semantics only; synthetic values here are parser tests, never ML labels."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    'qualify_foodcom', Path(__file__).resolve().parents[2] / 'scripts/qualify_foodcom.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def test_r_lists_preserve_missing_and_embedded_commas():
    assert audit.r_list('c("lemons, rind of", NA, "1/4")') == ['lemons, rind of', None, '1/4']
    assert audit.r_list('"Indian"') == ['Indian']
    assert audit.r_list('NA') == []
    assert audit.r_list(r'c("a \"quoted\" word", "b")') == ['a "quoted" word', 'b']


@pytest.mark.parametrize('value', ['c(1, 2)', '__import__("os")', 'c("x", broken)'])
def test_unknown_list_syntax_is_rejected(value):
    with pytest.raises(ValueError):
        audit.r_list(value)


@pytest.mark.parametrize('value', ['NaN', 'inf', '-1', 'NA', ''])
def test_invalid_nutrition_is_not_zero(value):
    assert audit.number(value) is None


def test_timestamps_require_timezone_and_normalize():
    assert audit.timestamp('2000-01-01') is None
    assert audit.timestamp('2000-01-01T01:00:00+01:00') == '2000-01-01T00:00:00+00:00'
    assert audit.number('0') == 0
