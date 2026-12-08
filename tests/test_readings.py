"""Turning a raw reading into a published value."""

from __future__ import annotations

import math

import pytest

from .conftest import load_module

finite_or_none = load_module("meter").finite_or_none


def test_a_reading_is_rounded() -> None:
    assert finite_or_none(230.123456, 4) == 230.1235


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_a_reading_that_is_not_a_number_becomes_none(value: float) -> None:
    assert finite_or_none(value, 4) is None


def test_a_missing_reading_stays_none() -> None:
    """The device library reports a NaN register as None."""
    assert finite_or_none(None, 4) is None


def test_negative_zero_becomes_zero() -> None:
    result = finite_or_none(-0.0, 4)
    assert result == 0.0
    assert math.copysign(1.0, result) == 1.0
