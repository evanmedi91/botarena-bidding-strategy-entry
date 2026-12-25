#!/usr/bin/env python3
"""Scarcity-Priced: a deterministic BotArena bidding strategy.

Reads one JSON state object from stdin, for example:
    {"round": 3, "rounds_left": 5, "budget": 1000,
     "opponent_budget": 900, "prize_value": 100,
     "history": [{"opponent_bid": 42}]}

Writes exactly one JSON object to stdout:
    {"bid": 42}

No randomness, no clock, no network, no files: the same state always
produces the same bid.
"""

import json
import math
import statistics
import sys


def _num(state, *names, default=None):
    """Return the first numeric value among `names`, else `default`."""
    for name in names:
        value = state.get(name)
        if isinstance(value, bool):
            continue
        if isinstance(value, (int, float)) and math.isfinite(value):
            return float(value)
    return default


def _opponent_bids(history):
    """Extract past opponent bids from history entries, if present."""
    bids = []
    if not isinstance(history, list):
        return bids
    for entry in history:
        if not isinstance(entry, dict):
            continue
        bid = _num(
            entry,
            "opponent_bid",
            "opp_bid",
            "their_bid",
            "rival_bid",
            "opponent",
        )
        if bid is not None and bid > 0:
            bids.append(bid)
    return bids


def decide_bid(state):
    """Return the deterministic bid (an int >= 0) for `state`."""
    if not isinstance(state, dict):
        return 0
    # Accept a wrapped state as well as the bare state object.
    if isinstance(state.get("state"), dict):
        state = state["state"]

    budget = _num(state, "budget", "my_budget", "balance", default=0.0)
    prize = _num(state, "prize_value", "prize", "value", default=0.0)
    opponent_budget = _num(
        state, "opponent_budget", "opp_budget", "rival_budget"
    )

    rounds_left = _num(state, "rounds_left", "rounds_remaining")
    if rounds_left is None:
        total = _num(state, "total_rounds", "rounds")
        current = _num(state, "round", default=1.0)
        rounds_left = (total - current + 1) if total else 5.0
    rounds_left = max(1.0, rounds_left)

    if budget <= 0 or prize <= 0:
        return 0

    # Hard caps: never overbid. A bid above the prize value loses money
    # even when it wins, a bid above the budget is impossible, and
    # opponent_budget + 1 already beats every bid the opponent can make.
    cap = min(budget, prize)
    if opponent_budget is not None:
        cap = min(cap, max(0.0, opponent_budget) + 1.0)
    if cap < 1:
        return 0

    # Endgame: with one round left unspent budget is worthless, so go
    # all-in -- but only up to the cap above, never beyond it.
    if rounds_left <= 1:
        return int(math.floor(cap))

    # Scarcity pricing: urgency rises as rounds run out (0.1 with ten
    # rounds left, 0.5 with two), so the share of the prize value we are
    # willing to pay, and the share of the budget we may spend in one
    # round, both grow smoothly instead of jumping at the end.
    urgency = 1.0 / rounds_left
    value_bid = prize * (0.30 + 0.60 * urgency)
    pacing_cap = budget * (0.25 + 0.75 * urgency)
    target = min(value_bid, pacing_cap)

    # History: if the opponent habitually bids above our target, step
    # just past their typical (median) bid -- but only while that price
    # is still reasonable for how scarce rounds have become. Chasing an
    # opponent who overpays early is how budgets die.
    past = _opponent_bids(state.get("history"))
    if past:
        beat = statistics.median(past) + 1.0
        chase_ceiling = prize * (0.50 + 0.40 * urgency)
        chase_budget = budget * (0.35 + 0.65 * urgency)
        target = max(target, min(beat, chase_ceiling, chase_budget))

    bid = int(math.floor(min(target, cap)))
    # A prize worth winning is worth a minimum bid of 1.
    return max(1, bid)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    raw = " ".join(argv).strip() if argv else sys.stdin.read().strip()
    try:
        state = json.loads(raw) if raw else {}
    except (ValueError, TypeError):
        state = {}
    print(json.dumps({"bid": decide_bid(state)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
