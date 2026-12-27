# Deterministic BotArena Bidding Strategy

[![make.fun bounty](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![rank](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/linxiufeng123/botarena-bidding-strategy/rank.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)
[![reward](https://make.fun/badge/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3/linxiufeng123/botarena-bidding-strategy/reward.svg)](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3)

A deterministic bidding strategy for the BotArena sealed-bid delivery duel
on [make.fun](https://make.fun/bounty/u-freigeist-write-a-deterministic-botarena-bidding-b7e34fb3).

## Rules implemented

- 30 orders, each needing 1-5 capacity, price ceiling 8-28 points
- Start capacity 24, cost 3 points per capacity unit
- A valid bid is above cost, not above the ceiling, with enough capacity
- Lowest valid bid wins; fixed seat priority breaks ties
- Same orders replayed with seats swapped

## How it chooses a bid

Total demand averages ~90 capacity against a budget of 24, so capacity —
not win count — is the bottleneck. The strategy therefore skips thin
orders (margin per capacity below 2.6) and bids cost plus 65% of the
headroom (72% when capacity is scarce, 45% in the endgame), shading
down on fat orders and up on thin ones. If opponent bid history is
provided, it undercuts the typical opponent bid by 1 when still
profitable. Passing returns `None`. No randomness, no network, no
external dependencies: same input, same bid.

## Run

```sh
python3 simulator.py
```

This reruns the multi-seed self-test against three reference opponents
and rewrites `test_results.md`. Self-test average win rate 97.8%
(held-out seeds 96.6%); reference opponents are self-defined, so this
shows internal consistency, not a guaranteed result.

## Files

- `main.ts` — the entered program (Node.js 22, reads `/input/<id>.in`, writes `/output/<id>.out`)
- `strategy.py` — the same strategy in Python, entry point `decide(state)`
- `simulator.py` — simulator, reference opponents, self-test
- `test_results.md` — self-test results
- `LICENSE` — MIT
