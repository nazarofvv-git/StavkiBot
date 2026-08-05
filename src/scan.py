"""End-to-end value scan.

Ties the pieces together: for each upcoming match we estimate outcome
probabilities with the internal model, compare them against the bookmaker's
decimal odds, and surface any selection whose value exceeds the threshold.

Run it directly:

    python -m src.scan            # dry run, prints value bets
    python -m src.scan --notify   # also send a Telegram alert (needs secrets)

The real project would fetch matches and odds from pari.ru. This module ships
with a small set of sample fixtures so the flow is runnable end to end without
network access or scraping.
"""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass

from src.model import PlayerSignals, estimate_match_probs
from src.telegram_notify import send_message
from src.value import value_pct

DEFAULT_THRESHOLD_PCT = 5.0


@dataclass
class Selection:
    """One side of a match market: a player and the book's decimal odds."""

    player: PlayerSignals
    decimal_odds: float


@dataclass
class Match:
    tournament: str
    a: Selection
    b: Selection


@dataclass
class ValueBet:
    match: str
    player: str
    model_prob: float
    decimal_odds: float
    value_pct: float


def find_value_bets(
    matches: list[Match], threshold_pct: float = DEFAULT_THRESHOLD_PCT
) -> list[ValueBet]:
    """Return every selection whose modelled value beats the threshold."""
    bets: list[ValueBet] = []
    for match in matches:
        p_a, p_b = estimate_match_probs(match.a.player, match.b.player)
        for selection, prob in ((match.a, p_a), (match.b, p_b)):
            vp = value_pct(prob, selection.decimal_odds)
            if vp > threshold_pct:
                bets.append(
                    ValueBet(
                        match=f"{match.a.player.name} vs {match.b.player.name}",
                        player=selection.player.name,
                        model_prob=prob,
                        decimal_odds=selection.decimal_odds,
                        value_pct=vp,
                    )
                )
    return bets


def format_bet(bet: ValueBet) -> str:
    return (
        f"{bet.player} ({bet.match}) @ {bet.decimal_odds:.2f} | "
        f"model {bet.model_prob * 100:.1f}% | value +{bet.value_pct:.1f}%"
    )


def sample_matches() -> list[Match]:
    """A few illustrative fixtures spanning value and no-value cases."""
    return [
        Match(
            tournament="ATP Demo Open",
            a=Selection(
                PlayerSignals(
                    name="A. Strong",
                    ranking=8,
                    surface_win_rate=0.72,
                    last_10_wins=8,
                    days_since_last_match=4,
                    h2h_wins=3,
                    h2h_losses=1,
                ),
                decimal_odds=2.10,
            ),
            b=Selection(
                PlayerSignals(
                    name="B. Steady",
                    ranking=25,
                    surface_win_rate=0.55,
                    last_10_wins=5,
                    days_since_last_match=6,
                    h2h_wins=1,
                    h2h_losses=3,
                ),
                decimal_odds=1.80,
            ),
        ),
        Match(
            tournament="WTA Demo Cup",
            a=Selection(
                PlayerSignals(
                    name="C. Rusty",
                    ranking=40,
                    surface_win_rate=0.48,
                    last_10_wins=4,
                    days_since_last_match=28,
                ),
                decimal_odds=1.95,
            ),
            b=Selection(
                PlayerSignals(
                    name="D. Fresh",
                    ranking=35,
                    surface_win_rate=0.58,
                    last_10_wins=7,
                    days_since_last_match=5,
                ),
                decimal_odds=1.90,
            ),
        ),
    ]


def run_scan(threshold_pct: float = DEFAULT_THRESHOLD_PCT, notify: bool = False) -> list[ValueBet]:
    matches = sample_matches()
    bets = find_value_bets(matches, threshold_pct=threshold_pct)

    if not bets:
        print(f"No value bets found (threshold > {threshold_pct:.0f}%).")
        return bets

    print(f"Found {len(bets)} value bet(s) (threshold > {threshold_pct:.0f}%):")
    for bet in bets:
        print(f"  - {format_bet(bet)}")

    if notify:
        if not (os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID")):
            print(
                "\n[notify] TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set; skipping alert."
            )
        else:
            text = "Value bets:\n" + "\n".join(format_bet(b) for b in bets)
            send_message(text)
            print("\n[notify] Telegram alert sent.")

    return bets


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan sample matches for value bets.")
    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_THRESHOLD_PCT,
        help="Minimum value percent to alert on (default: 5).",
    )
    parser.add_argument(
        "--notify",
        action="store_true",
        help="Send a Telegram alert for any value bets found.",
    )
    args = parser.parse_args()
    run_scan(threshold_pct=args.threshold, notify=args.notify)


if __name__ == "__main__":
    main()
