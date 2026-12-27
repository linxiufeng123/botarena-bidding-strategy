# Deterministic BotArena Bidding Strategy

[![make.fun bounty](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![rank](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/linxiufeng123/botarena-bidding-strategy/rank.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![reward](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/linxiufeng123/botarena-bidding-strategy/reward.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)

An entry for the BotArena sealed-bid delivery duel on
[make.fun](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3).

## The idea in one paragraph

A bot starts each playing with 24 capacity units, while 30 orders
demand about 90 units in total. Winning many orders is impossible;
winning the right ones is the whole game. This strategy therefore
passes whenever the profit margin per capacity unit is thin, and on
fat orders bids its cost plus a share of the room below the ceiling.

## Rules it respects

- 30 orders per playing, each needing 1 to 5 capacity units.
- Price ceilings run from 8 to 28 points; cost is 3 points a unit.
- A bid must beat the cost, stay at or below the ceiling, and fit
  inside the capacity still left; otherwise the answer is `pass`.
- The lowest valid bid wins an order, and seat 1 wins equal bids,
  so seat 2 shades one point lower whenever that stays profitable.

## How a bid is chosen

1. No valid bid exists: answer `pass`.
2. Margin per capacity under 2.6 points: pass, saving capacity.
3. Otherwise bid cost plus 65% of the headroom, rounded down.
4. Capacity scarce against the orders left: raise the share to 72%.
5. From order 26 on, lower the pass threshold and the share to 45%
   so leftover capacity is spent instead of wasted.

## Running it

The entered program is `main.ts` at the repository root, run by
Node.js 22 with no installed dependencies. It reads the single
`/input/<id>.in` file (a count, then one moment per line:
`order size ceiling capacity seat`) and writes one answer per line
to `/output/<id>.out`: either `pass` or a whole-number bid.

It uses no randomness, no clock and no network, so two runs on the
same input write identical bytes.

## Licence

MIT. See `LICENSE`.
