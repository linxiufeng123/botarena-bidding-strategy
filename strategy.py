"""Deterministic BotArena bidding strategy (local prototype).

Rules taken from the scan file:
- 30 orders, each requiring 1-5 capacity
- price ceiling 8-28 per order
- starting capacity 24, cost 3 per capacity
- lower valid bid wins; fixed seat wins ties; seats swap and replay

VERIFIED 2026-12-27 against the official bounty page and requirements:
a valid bid is above the bot's cost (3 points per capacity unit), not
above the order's price ceiling (8-28 points), with enough capacity
left; the lowest valid bid wins, fixed seat priority breaks ties, and
the same orders replay with seats swapped. A bid is therefore the TOTAL
price for the order in points; profit is bid - 3 * size. The brief sets
no fixed function signature: submit source code plus a short note.
Passing is not specified, so decide() returns None and documents it.

No randomness, no network, no external dependencies. Same input -> same bid.
"""

from math import ceil

COST_PER_CAPACITY = 3
TOTAL_ORDERS = 30
START_CAPACITY = 24

# Tuned against the three reference opponents in simulator.py
# (multi-seed self-test; see test_results.md).
PARAMS = {
    "base_fraction": 0.65,     # share of (ceiling - cost) kept as margin
    "scarce_fraction": 0.72,   # when capacity is scarce vs future demand
    "endgame_fraction": 0.45,  # late, with capacity to spare
    "min_margin_per_cap": 2.6, # capacity is the bottleneck: skip thin orders
}


def decide(state, params=None):
    """Return an integer total-price bid, or None to pass.

    state keys (all optional except size/ceiling):
        size: capacity required by this order (1-5)
        ceiling: maximum allowed total price (8-28)
        capacity_left: my remaining capacity (default 24)
        order_index: 0-based index of this order (default 0)
        orders_left: orders remaining including this one
        opponent_bid_ratios: past opponent bids as bid/ceiling, if known
    """
    p = dict(PARAMS)
    if params:
        p.update(params)

    size = int(state["size"])
    ceiling = int(state["ceiling"])
    capacity_left = int(state.get("capacity_left", START_CAPACITY))
    order_index = int(state.get("order_index", 0))
    orders_left = int(state.get("orders_left", TOTAL_ORDERS - order_index))

    cost = COST_PER_CAPACITY * size
    if size > capacity_left or ceiling <= cost:
        return None

    headroom = ceiling - cost
    margin_per_cap = headroom / size

    # Expected future demand if average order size is 3.
    future_demand = max(1, orders_left * 3)
    scarcity = capacity_left / future_demand  # <1 means capacity is tight
    endgame = orders_left <= 6 and capacity_left >= size * 2

    if margin_per_cap < p["min_margin_per_cap"] and not endgame:
        return None

    if endgame:
        fraction = p["endgame_fraction"]
    elif scarcity < 0.55:
        fraction = p["scarce_fraction"]
    elif scarcity < 0.85:
        fraction = (p["base_fraction"] + p["scarce_fraction"]) / 2
    else:
        fraction = p["base_fraction"]

    # Valuable orders (high margin per capacity) are worth winning:
    # shade the bid down a little. Thin orders must pay for their capacity.
    if margin_per_cap >= 4:
        fraction *= 0.82
    elif margin_per_cap < 2:
        fraction = min(0.9, fraction * 1.18)

    bid = cost + max(1, ceil(headroom * fraction))

    # If opponent history is available, undercut their typical bid by 1
    # when that still leaves a profit. Deterministic: uses only past data.
    ratios = state.get("opponent_bid_ratios") or []
    if ratios:
        typical = sum(ratios) / len(ratios)
        undercut = int(typical * ceiling) - 1
        if cost < undercut < bid:
            bid = undercut

    return max(cost + 1, min(ceiling, bid))


def adapt_bid(state, interface="total"):
    """Adapter for the unknown official interface. VERIFY BEFORE SUBMITTING.

    interface="total":    bid is total order price (our assumption)
    interface="per_unit": bid is price per capacity unit
    Returns None for a pass in both cases.
    """
    bid = decide(state)
    if bid is None:
        return None
    if interface == "per_unit":
        return bid / int(state["size"])
    return bid
