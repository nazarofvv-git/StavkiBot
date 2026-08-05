from src.model import PlayerSignals
from src.scan import Match, Selection, find_value_bets, run_scan, sample_matches


def _match(odds_a: float, odds_b: float) -> Match:
    return Match(
        tournament="Test",
        a=Selection(PlayerSignals(name="A", ranking=5), odds_a),
        b=Selection(PlayerSignals(name="B", ranking=60), odds_b),
    )


def test_find_value_bets_flags_generous_odds():
    # Player A is much stronger; very generous odds on A should be value.
    bets = find_value_bets([_match(odds_a=3.0, odds_b=1.3)])
    assert any(b.player == "A" for b in bets)


def test_find_value_bets_empty_when_odds_efficient():
    # Tight odds against a strong favourite -> no value.
    bets = find_value_bets([_match(odds_a=1.05, odds_b=1.05)], threshold_pct=5.0)
    assert bets == []


def test_threshold_is_respected():
    match = _match(odds_a=3.0, odds_b=1.3)
    lenient = find_value_bets([match], threshold_pct=1.0)
    strict = find_value_bets([match], threshold_pct=99.0)
    assert len(lenient) >= len(strict)


def test_run_scan_end_to_end_without_notify(capsys):
    bets = run_scan(notify=False)
    out = capsys.readouterr().out
    assert isinstance(bets, list)
    assert "value bet" in out.lower()


def test_sample_matches_are_wellformed():
    matches = sample_matches()
    assert matches
    for m in matches:
        assert m.a.decimal_odds > 1
        assert m.b.decimal_odds > 1
