"""Compare C++ replay with a deliberately slow linear reference book."""
import random
import subprocess
import sys

rng = random.Random(42)
events, expected, live = [], [], {}
for i in range(1, 5001):
    if live and rng.random() < 0.2:
        victim = rng.choice(list(live))
        events.append(f"C {victim}")
        del live[victim]
    else:
        side = rng.choice("BS")
        price, qty = rng.randint(95, 105), rng.randint(1, 10)
        events.append(f"{side} {i} {price} {qty}")
        sign = 1 if side == "B" else -1
        candidates = sorted((sign * p, j) for j, (s, p, _) in live.items()
                            if s != side and sign * p <= sign * price)
        for _, j in candidates:
            maker = live[j]
            size = min(qty, maker[2])
            expected.append(f"TRADE {j} {i} {maker[1]} {size}")
            qty -= size
            maker[2] -= size
            if not maker[2]:
                del live[j]
            if not qty:
                break
        if qty:
            live[i] = [side, price, qty]
    bid = max((p for s, p, _ in live.values() if s == "B"), default=0)
    ask = min((p for s, p, _ in live.values() if s == "S"), default=0)
    expected.append(f"BBO {bid} {ask}")

result = subprocess.run([sys.argv[1]], input="\n".join(events), text=True,
                        capture_output=True, check=True)
assert result.stdout.splitlines() == expected
for bad in ["C 1", "B 1 99 0", "S 1 99 1\nB 1 99 1"]:
    assert subprocess.run([sys.argv[1]], input=bad, text=True, capture_output=True).returncode == 1
print("5000 events matched and 3 invalid streams rejected")
