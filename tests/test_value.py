import math

import pytest

from src.value import implied_prob, is_value, value_pct


def test_implied_prob():
    assert implied_prob(2.0) == pytest.approx(0.5)
    assert implied_prob(4.0) == pytest.approx(0.25)


def test_implied_prob_rejects_bad_odds():
    with pytest.raises(ValueError):
        implied_prob(1.0)


def test_value_pct_positive_when_model_beats_book():
    # Model says 60%, book implies 50% -> +20% relative edge.
    assert value_pct(0.60, 2.0) == pytest.approx(20.0)


def test_value_pct_negative_when_model_below_book():
    assert value_pct(0.40, 2.0) == pytest.approx(-20.0)


def test_is_value_threshold():
    assert is_value(0.60, 2.0, threshold_pct=5.0) is True
    assert is_value(0.51, 2.0, threshold_pct=5.0) is False


def test_value_pct_is_finite():
    assert math.isfinite(value_pct(0.5, 1.5))
