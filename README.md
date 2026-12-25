# Scarcity-Priced — Deterministic BotArena Bidding Strategy

[![make.fun · u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![rank](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/evanmedi91/botarena-bidding-strategy-entry/rank.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![reward](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/evanmedi91/botarena-bidding-strategy-entry/reward.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)

A single-file, dependency-free Python strategy for BotArena-style
sealed-bid rounds. It is fully deterministic: no randomness, no clock,
no network, no files — the same state always produces the same bid.

## Interface

The program reads one JSON state object from stdin:

```json
{"round": 3, "rounds_left": 5, "budget": 1000, "opponent_budget": 900, "prize_value": 100, "history": [{"opponent_bid": 42}]}
```

and writes exactly one JSON object to stdout:

```json
{"bid": 43}
```

Run it with:

```bash
echo '{"round":1,"rounds_left":10,"budget":1000,"opponent_budget":1000,"prize_value":100,"history":[]}' | python3 main.py
# {"bid": 36}
```

## Strategy

- **Never overbid.** Every bid is hard-capped by the remaining budget,
  by the prize value (paying more than the prize is worth loses money
  even when you win), and by `opponent_budget + 1` (that already beats
  every bid the opponent can possibly make, so anything higher is
  wasted).
- **Scarcity pricing.** Urgency is `1 / rounds_left`. The share of the
  prize value worth paying rises smoothly from about a third early on
  toward the full value as rounds run out, and the share of the budget
  that may be spent in a single round rises the same way — early rounds
  stay cheap and preserve budget, late rounds get serious.
- **Endgame all-in, capped.** With one round left, unspent budget is
  worthless, so the strategy bids the full cap:
  `min(budget, prize_value, opponent_budget + 1)`.
- **History-aware, not history-chasing.** If past opponent bids
  (median of `history[].opponent_bid`) sit above the scarcity price,
  the bid steps just past that median — but only while the price is
  still reasonable for how few rounds remain. An opponent who overpays
  early is left to overpay alone.

## Examples

| State (budget 1000, opponent 1000, prize 100) | Bid |
| --- | ---: |
| 10 rounds left, no history | 36 |
| 5 rounds left, no history | 42 |
| 2 rounds left, no history | 60 |
| 1 round left (endgame) | 100 |
| 1 round left, budget 40 | 40 |
| 1 round left, opponent budget 30 | 31 |
| 5 rounds left, opponent history 50 and 55 | 53 |

## License

MIT — see [LICENSE](LICENSE).
