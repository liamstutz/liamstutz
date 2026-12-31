from itertools import product
from storage import optimize

for curve in product((-10, 0, 7, 20), repeat=4):
    value, path = optimize(curve, capacity=2)
    def cash(stocks):
        return sum((a-b)*p - 3*abs(a-b) for a, b, p in zip(stocks, stocks[1:], curve))
    paths = [(0, *middle, 0) for middle in product(range(3), repeat=3)]
    feasible = [s for s in paths if all(a-b <= 1 for a, b in zip(s, s[1:]))]
    assert tuple(path) in feasible
    assert cash(path) == value == max(map(cash, feasible))
try:
    optimize([100], initial=2)
except ValueError:
    pass
else:
    raise AssertionError("accepted infeasible terminal stock")
print("256 curves matched exhaustive search")
