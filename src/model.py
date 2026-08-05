"""
Tennis probability model (heuristic baseline).

"Own model" = estimate true outcome probability from public signals
(rankings, surface, recent form, H2H, fatigue), not from bookmaker odds.
Book odds are only used later to measure value.

This baseline is intentionally simple and transparent. Replace
`estimate_match_probs` with a stronger model when you have data.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PlayerSignals:
    name: str
    ranking: int | None = None  # lower is better; None = unknown
    surface_win_rate: float | None = None  # 0..1 on current surface
    last_10_wins: int | None = None  # wins in last 10 completed matches
    days_since_last_match: int | None = None
    h2h_wins: int | None = None
    h2h_losses: int | None = None


def _clamp(x: float, lo: float = 0.02, hi: float = 0.98) -> float:
    return max(lo, min(hi, x))


def estimate_match_probs(a: PlayerSignals, b: PlayerSignals) -> tuple[float, float]:
    """
    Return (P(A wins match), P(B wins match)).

    Scoring is relative; we convert score difference to a logistic probability.
    """
    score_a = 0.0
    score_b = 0.0

    if a.ranking and b.ranking:
        # Ranking gap: ~0.02 strength per rank place, capped
        gap = max(-40, min(40, b.ranking - a.ranking))
        score_a += gap * 0.02
        score_b -= gap * 0.02

    if a.surface_win_rate is not None and b.surface_win_rate is not None:
        score_a += (a.surface_win_rate - 0.5) * 1.2
        score_b += (b.surface_win_rate - 0.5) * 1.2

    if a.last_10_wins is not None and b.last_10_wins is not None:
        score_a += (a.last_10_wins - 5) * 0.08
        score_b += (b.last_10_wins - 5) * 0.08

    if a.days_since_last_match is not None:
        # Mild fatigue / rust: too many matches in a row OR long layoff
        if a.days_since_last_match <= 1:
            score_a -= 0.08
        elif a.days_since_last_match >= 21:
            score_a -= 0.05
    if b.days_since_last_match is not None:
        if b.days_since_last_match <= 1:
            score_b -= 0.08
        elif b.days_since_last_match >= 21:
            score_b -= 0.05

    if (
        a.h2h_wins is not None
        and a.h2h_losses is not None
        and (a.h2h_wins + a.h2h_losses) >= 3
    ):
        total = a.h2h_wins + a.h2h_losses
        h2h = a.h2h_wins / total
        score_a += (h2h - 0.5) * 0.4
        score_b -= (h2h - 0.5) * 0.4

    # Logistic on score difference
    diff = score_a - score_b
    p_a = 1.0 / (1.0 + pow(2.718281828, -diff))
    p_a = _clamp(p_a)
    return p_a, 1.0 - p_a
