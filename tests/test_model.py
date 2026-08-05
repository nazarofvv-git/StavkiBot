import pytest

from src.model import PlayerSignals, estimate_match_probs


def test_probs_sum_to_one():
    a = PlayerSignals(name="A", ranking=10)
    b = PlayerSignals(name="B", ranking=50)
    p_a, p_b = estimate_match_probs(a, b)
    assert p_a + p_b == pytest.approx(1.0)


def test_better_ranked_player_is_favoured():
    strong = PlayerSignals(name="Strong", ranking=5)
    weak = PlayerSignals(name="Weak", ranking=80)
    p_strong, _ = estimate_match_probs(strong, weak)
    assert p_strong > 0.5


def test_probs_are_clamped():
    strong = PlayerSignals(
        name="Strong", ranking=1, surface_win_rate=0.99, last_10_wins=10
    )
    weak = PlayerSignals(
        name="Weak", ranking=400, surface_win_rate=0.01, last_10_wins=0
    )
    p_strong, p_weak = estimate_match_probs(strong, weak)
    assert 0.02 <= p_weak <= 0.98
    assert 0.02 <= p_strong <= 0.98


def test_symmetric_signals_give_even_match():
    a = PlayerSignals(name="A", ranking=20, surface_win_rate=0.5, last_10_wins=5)
    b = PlayerSignals(name="B", ranking=20, surface_win_rate=0.5, last_10_wins=5)
    p_a, p_b = estimate_match_probs(a, b)
    assert p_a == pytest.approx(0.5)
    assert p_b == pytest.approx(0.5)
