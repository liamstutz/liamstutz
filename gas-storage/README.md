# Gas Storage Optimizer

Choose when to inject or withdraw gas under capacity limits, daily flow limits and fees. Checked against exhaustive search on 256 price curves.

Run from this folder with Python 3.10+.

```sh
python3 storage.py 210 200 280 320 270
python3 storage.py --capacity 2 --fee 10 210 200 280 320 270
python3 check.py
```

The first synthetic curve earns 242 cents in model cash flow. Buy one unit at 210 and two at 200, then sell one each period. Waiting for 200 alone misses one sale because the injection limit is two.

Prices and one-way fees are cents per unit. Positive flows add stock. Set --initial and --target for boundary inventories, --inject and --withdraw for per-period limits. Starting stock is already owned and terminal stock gets no salvage credit.

For each period and ending inventory, keep the best cumulative cash flow and its predecessor. Backtrack from the required terminal inventory. With T periods, C capacity and R feasible actions per state this takes O(TCR) time and O(TC) memory. Assumes a known curve without losses, discounting or price uncertainty.
