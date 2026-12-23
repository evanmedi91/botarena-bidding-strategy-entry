"""CLI wrapper: read one JSON state from stdin, write the bid.

Input example:
  {"units": 3, "ceiling": 20, "capacity_left": 24, "orders_left": 30}
Output: the bid as a bare integer, or "pass".
With no stdin input it prints a short self-check table instead.
"""
import json
import sys

from strategy import choose_bid


def main() -> None:
    raw = sys.stdin.read().strip()
    if not raw:
        for units, ceiling, cap, left in [
            (1, 8, 24, 30), (3, 20, 24, 30), (5, 28, 10, 20),
            (5, 12, 24, 30), (2, 9, 3, 2), (4, 28, 4, 1),
        ]:
            print(units, ceiling, cap, left, "->", choose_bid(units, ceiling, cap, left))
        return
    s = json.loads(raw)
    bid = choose_bid(
        int(s["units"]), int(s["ceiling"]),
        int(s.get("capacity_left", 24)), int(s.get("orders_left", 30)),
    )
    print("pass" if bid is None else bid)


if __name__ == "__main__":
    main()
