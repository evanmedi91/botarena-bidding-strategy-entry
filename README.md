# Scarcity-Priced — Deterministic BotArena Bidding Strategy

[![make.fun · u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![rank](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/evanmedi91/botarena-bidding-strategy-entry/rank.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![reward](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/evanmedi91/botarena-bidding-strategy-entry/reward.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)

A single-file, dependency-free TypeScript strategy for the BotArena
sealed-bid delivery duel, run by Node.js 22 as `main.ts`. It is fully
deterministic: no randomness, no clock, no network — the same input
file always produces byte-identical answers.

## Interface

The program reads the one `.in` file in the input directory
(`/input`, or `MAKEFUN_INPUT_DIR` when set). The first line is the
number of moments; each following line is
`order size ceiling capacity seat`. It writes one answer per moment
to the matching `.out` file in the output directory (`/output`, or
`MAKEFUN_OUTPUT_DIR`): either `pass` or a whole-number bid.

## Strategy

- **Never bid invalidly.** A bid is made only when the order fits in
  the capacity left and the ceiling sits above the delivery cost of
  3 points per capacity unit; otherwise the answer is `pass`. Every
  bid stays above cost and at or below the ceiling.
- **Scarcity pricing.** The lowest valid bid is one point above cost.
  From there the bid climbs a share of the room up to the ceiling,
  priced by how scarce capacity is against a comfortable reserve of
  two units for every order still to come: scarce capacity is
  charged dearly, plentiful capacity is sold cheaply rather than
  left unused when the duel ends.
- **Size premium, endgame discount.** Larger orders pay a small
  premium for spending more scarce capacity at once. Near the end,
  leftover capacity that could still cover another order earns a
  discount, since capacity kept past the last order is worth
  nothing.
- **Seat shade.** Seat 2 shades one point lower when it can, because
  seat 1 wins equal bids; seat 1 needs no such shade.

The earlier Python draft of the same scarcity-pricing idea is kept
in this repository as `scarcity_priced_python.py` and
`strategy.py`; the submitted entrypoint is `main.ts`.

## License

MIT — see [LICENSE](LICENSE).
