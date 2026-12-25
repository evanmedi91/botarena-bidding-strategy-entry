// Scarcity-Priced — deterministic BotArena bidding strategy.
//
// Short note on how a bid is chosen:
// - A bid is only made when a valid one exists: the order must fit in
//   the capacity left and its ceiling must sit above the delivery
//   cost of 3 points per capacity unit. Otherwise the answer is pass.
// - The lowest valid bid is one point above cost. From there the bid
//   climbs a share of the room up to the ceiling, and that share is
//   priced by scarcity: capacity is compared with a comfortable
//   reserve of two units for every order still to come, so scarce
//   capacity is charged dearly and plentiful capacity is sold cheaply
//   rather than left unused when the duel ends.
// - Larger orders carry a small premium because they spend more of
//   the scarce capacity at once. Near the end, leftover capacity
//   that could still cover another order earns a discount, since
//   capacity kept past the last order is worth nothing.
// - Seat 2 shades one point lower when it can, because seat 1 wins
//   equal bids; seat 1 needs no such shade.
// - Everything is integer arithmetic on the moment itself: no
//   randomness, no clock, no network, so the same input file always
//   produces byte-identical answers.

import { mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { basename, join } from "node:path";

interface Moment {
  order: number;
  size: number;
  ceiling: number;
  capacity: number;
  seat: number;
}

const COST_PER_UNIT = 3;
const ORDERS_IN_DUEL = 30;
const RESERVE_PER_ORDER = 2;

function clampPermille(value: number): number {
  if (value < 0) return 0;
  if (value > 1000) return 1000;
  return value;
}

function scarcityPermille(moment: Moment): number {
  const ordersLeft = Math.max(1, ORDERS_IN_DUEL + 1 - moment.order);
  const comfortableReserve = RESERVE_PER_ORDER * ordersLeft;
  const shortfall = comfortableReserve - moment.capacity;
  return clampPermille(Math.round((1000 * shortfall) / comfortableReserve));
}

function roomSharePermille(moment: Moment): number {
  const scarcity = scarcityPermille(moment);
  let share = 110 + Math.floor((580 * scarcity) / 1000);
  share += (moment.size - 1) * 25;
  const ordersLeft = Math.max(1, ORDERS_IN_DUEL + 1 - moment.order);
  if (ordersLeft <= 3 && moment.capacity >= moment.size * 2) {
    share -= 150;
  }
  if (share < 0) share = 0;
  if (share > 900) share = 900;
  return share;
}

function answerFor(moment: Moment): string {
  const cost = COST_PER_UNIT * moment.size;
  const lowestValidBid = cost + 1;
  if (moment.size > moment.capacity) return "pass";
  if (moment.ceiling < lowestValidBid) return "pass";
  const room = moment.ceiling - lowestValidBid;
  const share = roomSharePermille(moment);
  let bid = lowestValidBid + Math.floor((room * share) / 1000);
  if (moment.seat === 2 && bid > lowestValidBid) bid -= 1;
  if (bid < lowestValidBid) bid = lowestValidBid;
  if (bid > moment.ceiling) bid = moment.ceiling;
  return String(bid);
}

function parseMoments(text: string): Moment[] {
  const numbers = text
    .split(/\s+/)
    .filter((piece) => piece.length > 0)
    .map((piece) => Number.parseInt(piece, 10));
  const count = numbers.length > 0 ? numbers[0] : 0;
  const moments: Moment[] = [];
  for (let index = 0; index < count; index += 1) {
    const base = 1 + index * 5;
    moments.push({
      order: numbers[base],
      size: numbers[base + 1],
      ceiling: numbers[base + 2],
      capacity: numbers[base + 3],
      seat: numbers[base + 4],
    });
  }
  return moments;
}

function main(): void {
  const inputDir = process.env.MAKEFUN_INPUT_DIR ?? "/input";
  const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  const inputNames = readdirSync(inputDir)
    .filter((name) => name.endsWith(".in"))
    .sort();
  if (inputNames.length === 0) return;
  const inputName = inputNames[0];
  const moments = parseMoments(readFileSync(join(inputDir, inputName), "utf8"));
  const answers = moments.map((moment) => answerFor(moment));
  mkdirSync(outputDir, { recursive: true });
  const outputName = basename(inputName, ".in") + ".out";
  writeFileSync(join(outputDir, outputName), answers.join("\n") + "\n", "utf8");
}

main();
