import json
import sqlite3
from datetime import date
from pathlib import Path
from audit import score

rows = json.loads(Path(__file__).with_name("sample.json").read_text())["forecasts"]
end = date(2026, 12, 30)
assert score(rows, end)[-1] == ("TOTAL", 8, 0, 5, 3, 25.0)
assert score(rows, date(2026, 12, 3))[-1][1] == 3
flat = dict(rows[0], end_value=rows[0]["start_value"], hit=True)
assert score([flat], end)[-1] == ("TOTAL", 1, 1, 0, 0, None)
for invalid, error in [([rows[0]] * 2, sqlite3.IntegrityError),
                       ([dict(flat, issued="2030-01-01")], ValueError)]:
    try:
        score(invalid, end)
    except error:
        continue
    raise AssertionError("accepted invalid record")
print("snapshot, cutoff, tie, duplicate and chronology checks passed")
