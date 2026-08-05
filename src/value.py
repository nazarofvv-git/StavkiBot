"""Value / edge helpers for decimal odds."""

from __future__ import annotations


def implied_prob(decimal_odds: float) -> float:
    if decimal_odds <= 1:
        raise ValueError("decimal odds must be > 1")
    return 1.0 / decimal_odds


def value_pct(model_prob: float, decimal_odds: float) -> float:
    """Relative edge vs book implied probability, in percent."""
    ip = implied_prob(decimal_odds)
    if ip <= 0:
        raise ValueError("implied probability must be > 0")
    return (model_prob - ip) / ip * 100.0


def is_value(model_prob: float, decimal_odds: float, threshold_pct: float = 5.0) -> bool:
    return value_pct(model_prob, decimal_odds) > threshold_pct
