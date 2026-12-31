"""Recompute directional accuracy from resolved forecast records."""
import json
import math
import sqlite3
import sys
from datetime import date
from pathlib import Path


def score(rows, cutoff):
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE calls (
        metric TEXT NOT NULL, issued TEXT, direction INTEGER CHECK(direction IN (-1,1)),
        move INTEGER, PRIMARY KEY(metric, issued))""")
    for row in rows:
        observed, issued, resolved = (date.fromisoformat(row[k])
                                      for k in ("as_of", "issued", "end_date"))
        if not observed <= issued < resolved:
            raise ValueError("inconsistent observation dates")
        if resolved > cutoff:
            continue
        delta = row["end_value"] - row["start_value"]
        if not math.isfinite(delta):
            raise ValueError("nonfinite change")
        db.execute("INSERT INTO calls VALUES (?, ?, ?, ?)",
                   (row["metric"], issued.isoformat(), row["direction"],
                    (delta > 0) - (delta < 0)))
    return db.execute("""
        WITH scored AS (
            SELECT metric, move, direction = move AS hit FROM calls
        ), grouped AS (
            SELECT * FROM scored UNION ALL SELECT 'TOTAL', move, hit FROM scored
        )
        SELECT metric, count(*), sum(move = 0), sum(hit), sum(move = 1),
               round(100.0 * sum(hit - (move = 1)) / nullif(sum(move != 0), 0), 2)
        FROM grouped GROUP BY metric ORDER BY metric = 'TOTAL', metric
    """).fetchall()


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    until = date.fromisoformat(sys.argv[2] if len(sys.argv) > 2 else data["asOf"])
    print("metric rows flat correct always_up edge_pp")
    for record in score(data["forecasts"], until):
        print(*record)
