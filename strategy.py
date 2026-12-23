"""Deterministic bidding strategy for the BotArena sealed-bid delivery duel.

Rules recap: 30 orders, each needs 1-5 capacity units with a price ceiling
of 8-28 points. Each bot starts with 24 capacity. A valid bid is above the
cost of 3 points per unit, not above the ceiling, and needs enough capacity
left. The lowest valid bid wins; equal bids go to a fixed seat priority.
The same orders are played twice with seats swapped.

How this strategy chooses a bid
-------------------------------
Profit on a won order is bid - 3*units, but capacity is the scarce resource:
24 units against roughly 90 units of total demand, so winning everything
cheaply early starves later, richer orders. The bid therefore prices in a
scarcity margin per unit:

* Abundant capacity (capacity covers most of the expected remaining demand,
  ~3 units/order): bid aggressively low, cost + 1 point, to actually win.
* Scarce capacity: raise the margin per unit (up to +4) so capacity is only
  spent on orders that pay well; losing a cheap order is fine.
* Late in the duel (few orders left) unused capacity is worthless, so the
  margin decays back toward +1 to convert leftover capacity into points.
* Never bid at or below cost, never above the ceiling, never without the
  capacity to serve the order (pass instead). If even cost+1 exceeds the
  ceiling, pass: the order cannot be served profitably.

Everything is a pure function of the visible state: no randomness, no clock,
no I/O, so the same state always yields the same bid (deterministic), which
also makes the seat-swapped replay behave symmetrically.
"""

COST_PER_UNIT = 3
TOTAL_ORDERS = 30
START_CAPACITY = 24
AVG_UNITS_PER_ORDER = 3.0


def choose_bid(units, ceiling, capacity_left, orders_left):
    """Return the bid in points, or None to pass.

    units: capacity units this order needs (1-5)
    ceiling: price ceiling in points (8-28)
    capacity_left: this bot's remaining capacity
    orders_left: orders remaining including this one (1-30)
    """
    if units <= 0 or capacity_left < units or orders_left <= 0:
        return None
    cost = COST_PER_UNIT * units
    if cost + 1 > ceiling:
        return None  # cannot bid above cost and at/below ceiling

    # Scarcity: how much of the expected remaining demand we could serve.
    expected_demand = AVG_UNITS_PER_ORDER * orders_left
    coverage = capacity_left / expected_demand if expected_demand else 1.0
    # coverage >= 1 -> margin 1/unit; coverage -> 0 -> margin up to 4/unit.
    margin_per_unit = 1.0 + 3.0 * max(0.0, 1.0 - coverage)
    # Endgame decay: leftover capacity expires, so shade toward cost+1.
    if orders_left <= 5:
        margin_per_unit = 1.0 + (margin_per_unit - 1.0) * (orders_left - 1) / 4.0

    bid = cost + max(1, round(margin_per_unit * units))
    if bid > ceiling:
        # Only take it at the ceiling if that still leaves a real margin
        # per unit when capacity is scarce; otherwise pass and save capacity.
        if ceiling - cost >= 2 * units or coverage >= 0.8:
            bid = ceiling
        else:
            return None
    return bid


def bid_for_order(order, state):
    """Adapter accepting dict-shaped order/state (common harness shapes)."""
    return choose_bid(
        units=int(order.get("units", order.get("capacity", 0))),
        ceiling=int(order.get("ceiling", order.get("price_ceiling", 0))),
        capacity_left=int(state.get("capacity_left", state.get("capacity", START_CAPACITY))),
        orders_left=int(state.get("orders_left", state.get("remaining_orders", TOTAL_ORDERS))),
    )
