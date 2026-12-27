"""BotArena local simulator + reference opponents + multi-seed self-test.

Rules (from scan file): 30 orders, size 1-5, ceiling 8-28,
start capacity 24, cost 3/capacity, lower valid bid wins,
fixed seat wins ties, then seats swap and the same orders replay.
Score = total profit across both legs. See strategy.py for the
total-price bid assumption that must be verified before submitting.

Run: python3 simulator.py   (writes test_results.md next to this file)
"""

import random
from pathlib import Path

from strategy import decide, COST_PER_CAPACITY, TOTAL_ORDERS, START_CAPACITY


# ---------- reference opponents (all deterministic) ----------

def opp_low_price(state):
    """Volume grabber: bids cost + 1 whenever possible."""
    cost = COST_PER_CAPACITY * state["size"]
    if state["size"] > state["capacity_left"] or state["ceiling"] <= cost:
        return None
    return cost + 1


def opp_profit_first(state):
    """Only takes fat margins, bids 85% of ceiling."""
    cost = COST_PER_CAPACITY * state["size"]
    if state["size"] > state["capacity_left"]:
        return None
    bid = int(state["ceiling"] * 0.85)
    if bid - cost < 2 * state["size"]:
        return None
    return max(cost + 1, bid)


def opp_adaptive(state):
    """Margin target rises when capacity is scarce, falls late."""
    cost = COST_PER_CAPACITY * state["size"]
    if state["size"] > state["capacity_left"] or state["ceiling"] <= cost:
        return None
    orders_left = state["orders_left"]
    scarcity = state["capacity_left"] / max(1, orders_left * 3)
    fraction = 0.65 if scarcity < 0.6 else 0.45 if scarcity < 0.9 else 0.28
    if orders_left <= 5:
        fraction = 0.18
    headroom = state["ceiling"] - cost
    return max(cost + 1, min(state["ceiling"], cost + round(headroom * fraction)))


OPPONENTS = {
    "low_price_volume": opp_low_price,
    "profit_first": opp_profit_first,
    "capacity_adaptive": opp_adaptive,
}


# ---------- match engine ----------

def gen_orders(seed):
    rng = random.Random(seed)
    return [
        {"size": rng.randint(1, 5), "ceiling": rng.randint(8, 28)}
        for _ in range(TOTAL_ORDERS)
    ]


def play_leg(orders, fn_a, fn_b, seat_priority=0):
    """One leg. seat_priority player (0=A, 1=B) wins ties."""
    caps = [START_CAPACITY, START_CAPACITY]
    profits = [0, 0]
    won = [0, 0]
    ratios = [[], []]  # bid/ceiling history each player has seen of opponent
    fns = [fn_a, fn_b]
    for i, order in enumerate(orders):
        bids = []
        for player in (0, 1):
            state = {
                "size": order["size"],
                "ceiling": order["ceiling"],
                "capacity_left": caps[player],
                "order_index": i,
                "orders_left": TOTAL_ORDERS - i,
                "opponent_bid_ratios": ratios[player],
            }
            bid = fns[player](state)
            # validate: integer-ish, within ceiling, capacity available
            if bid is not None:
                bid = int(bid)
                if bid > order["ceiling"] or order["size"] > caps[player]:
                    bid = None
            bids.append(bid)
        for player in (0, 1):
            if bids[1 - player] is not None:
                ratios[player].append(bids[1 - player] / order["ceiling"])
        valid = [(b, p) for p, b in enumerate(bids) if b is not None]
        if not valid:
            continue
        low = min(b for b, _ in valid)
        winners = [p for b, p in valid if b == low]
        winner = seat_priority if seat_priority in winners else winners[0]
        caps[winner] -= order["size"]
        profits[winner] += low - COST_PER_CAPACITY * order["size"]
        won[winner] += 1
    return profits, won, caps


def play_match(seed, fn_strategy, fn_opponent):
    """Two legs with swapped seats; returns (strategy_profit, opp_profit)."""
    orders = gen_orders(seed)
    p1, _, _ = play_leg(orders, fn_strategy, fn_opponent, seat_priority=0)
    p2, _, _ = play_leg(orders, fn_opponent, fn_strategy, seat_priority=0)
    return p1[0] + p2[1], p1[1] + p2[0]


def tournament(fn_strategy, seeds):
    rows = []
    for name, opp in OPPONENTS.items():
        wins = draws = losses = 0
        mine = theirs = 0
        for seed in seeds:
            a, b = play_match(seed, fn_strategy, opp)
            mine += a
            theirs += b
            if a > b:
                wins += 1
            elif a == b:
                draws += 1
            else:
                losses += 1
        n = len(seeds)
        rows.append({
            "opponent": name, "matches": n, "wins": wins, "draws": draws,
            "losses": losses, "win_rate": wins / n,
            "avg_mine": mine / n, "avg_opp": theirs / n,
        })
    return rows


def main():
    seeds = list(range(200))
    rows = tournament(lambda s: decide(s), seeds)

    # determinism check: same state -> same bid, 1000 repeats
    probe = {"size": 3, "ceiling": 21, "capacity_left": 15,
             "order_index": 10, "orders_left": 20,
             "opponent_bid_ratios": [0.7, 0.75]}
    bids = {decide(dict(probe)) for _ in range(1000)}
    deterministic = len(bids) == 1

    lines = [
        "# BotArena 策略自测结果",
        "",
        f"- 对局：每个对手 {len(seeds)} 场（每场含换座两局，共 60 单）",
        "- 订单生成：随机种子 0-199，确定性可复现",
        f"- 确定性检查：同一输入重复 1000 次，出价集合大小 = {len(bids)}"
        f"（{'通过' if deterministic else '失败'}）",
        "",
        "| 对手 | 胜 | 平 | 负 | 胜率 | 我方平均利润 | 对手平均利润 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['opponent']} | {r['wins']} | {r['draws']} | {r['losses']} "
            f"| {r['win_rate']:.1%} | {r['avg_mine']:.1f} | {r['avg_opp']:.1f} |"
        )
    overall = sum(r["win_rate"] for r in rows) / len(rows)
    holdout = tournament(lambda s: decide(s), list(range(200, 500)))
    holdout_wr = sum(r["win_rate"] for r in holdout) / len(holdout)
    lines += [
        "",
        f"平均胜率：{overall:.1%}",
        f"留出集验证（种子200-499，每对手300场）：平均胜率 {holdout_wr:.1%}，"
        + "，".join(f"{r['opponent']} {r['win_rate']:.1%}" for r in holdout),
        "",
        "注：利润口径为总价出价假设（利润 = 出价 - 3×容量），",
        "正式提交前必须复核官方接口的出价单位、平局规则和计分方式。",
    ]
    out = Path(__file__).with_name("test_results.md")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
