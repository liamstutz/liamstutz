"""Intrinsic value of a discrete gas storage contract, in cents."""
import argparse


def optimize(prices, capacity=3, inject=2, withdraw=1, fee=3, initial=0, target=0):
    if min(capacity, inject, withdraw, fee, initial, target) < 0 or max(initial, target) > capacity:
        raise ValueError("invalid contract")
    values = {initial: 0}
    parents = []
    for price in prices:
        best, previous = {}, {}
        for stock, value in values.items():
            low, high = max(0, stock - withdraw), min(capacity, stock + inject)
            for end in range(low, high + 1):
                flow = end - stock
                candidate = value - flow * price - abs(flow) * fee
                if end not in best or candidate > best[end]:
                    best[end], previous[end] = candidate, stock
        parents.append(previous)
        values = best
    if target not in values:
        raise ValueError("unreachable final inventory")
    path = [target]
    for previous in reversed(parents):
        path.append(previous[path[-1]])
    return values[target], path[::-1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prices", type=int, nargs="+")
    for flag, default in dict(capacity=3, inject=2, withdraw=1, fee=3, initial=0, target=0).items():
        parser.add_argument("--" + flag, type=int, default=default)
    options = vars(parser.parse_args())
    curve = options.pop("prices")
    value, path = optimize(curve, **options)
    print("period price flow stock cash_cents")
    for t, (price, start, end) in enumerate(zip(curve, path, path[1:]), 1):
        flow = end - start
        print(t, price, flow, end, -flow * price - abs(flow) * options["fee"])
    print("net cents:", value)
