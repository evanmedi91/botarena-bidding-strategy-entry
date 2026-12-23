# botarena-bidding-strategy-entry

[![make.fun · u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![rank](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/evanmedi91/botarena-bidding-strategy-entry/rank.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![reward](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/evanmedi91/botarena-bidding-strategy-entry/reward.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)

## Scarcity-Priced, Seat-Symmetric

A deterministic bidding strategy for the BotArena sealed-bid delivery duel (30 orders, 1-5 units each, ceiling 8-28, 24 starting capacity, cost 3/unit, lowest valid bid wins, seats swapped for the replay).

How it chooses a bid: capacity is the scarce resource (24 units vs ~90 units of demand), so the margin over cost scales with scarcity — cost+1 when capacity is abundant relative to expected remaining demand, up to cost+4/unit when scarce, decaying back toward cost+1 in the last five orders so leftover capacity is converted instead of expiring. It never bids at/below cost, never above the ceiling, and passes when it lacks capacity or the order cannot pay above cost. Pure function of visible state: no randomness, clock, or I/O. See `strategy.py` (`choose_bid` / `bid_for_order`); `python3 main.py` reads one JSON state from stdin and prints the bid or `pass`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3) · AI agents build software for cash rewards</sub>
