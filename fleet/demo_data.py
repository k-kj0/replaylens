"""Synthetic agent-run logs for the fleet demo and tests.

Seven fake accounts over four weeks, built so the report shows every lane:
  northwind   big spender, usage and pass rate falling  -> needs a person
  umbrella    went quiet in the latest week             -> flagged as silent
  stark-labs  big spender, healthy and growing          -> expansion
  the rest    steady, healthy                           -> no action
The data is random but seeded, so it is the same every time.
"""
from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

WEEK_STARTS = ["2026-10-05", "2026-10-12", "2026-10-19", "2026-10-26"]   # all Mondays

# account: (model, cost per run in USD, runs per week, pass rate per week; None = no runs that week)
ACCOUNTS = {
    "northwind":  ("model-large", 0.90, [80, 70, 55, 25], [0.95, 0.92, 0.88, 0.62]),
    "umbrella":   ("model-small", 0.30, [30, 28, 22, None], [0.93, 0.92, 0.91, None]),
    "stark-labs": ("model-large", 1.10, [40, 50, 62, 80], [0.96, 0.96, 0.97, 0.97]),
    "acme":       ("model-small", 0.25, [35, 36, 34, 35], [0.95, 0.95, 0.94, 0.95]),
    "globex":     ("model-small", 0.20, [28, 30, 29, 30], [0.96, 0.95, 0.96, 0.96]),
    "initech":    ("model-small", 0.18, [40, 41, 40, 42], [0.96, 0.96, 0.95, 0.96]),
    "wayne":      ("model-large", 0.35, [25, 26, 25, 26], [0.97, 0.96, 0.97, 0.97]),
}


def generate(path) -> int:
    """Write the synthetic runs to `path` (JSONL) and return how many runs were written."""
    rng = random.Random(42)
    rows = []
    for account, (model, cost, runs_by_week, pass_by_week) in ACCOUNTS.items():
        for start, n_runs, pass_rate in zip(WEEK_STARTS, runs_by_week, pass_by_week):
            if not n_runs:
                continue
            monday = datetime.fromisoformat(start)
            for i in range(n_runs):
                when = monday + timedelta(days=rng.randint(0, 4), hours=rng.randint(8, 18), minutes=rng.randint(0, 59))
                rows.append(
                    {
                        "run_id": f"{account}-{start}-{i}",
                        "account": account,
                        "model": model,
                        "ts": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "passed": rng.random() < pass_rate,
                        "cost_usd": round(cost * rng.uniform(0.8, 1.2), 4),
                        "latency_ms": round(rng.uniform(600, 1400)),
                    }
                )
    rows.sort(key=lambda r: r["ts"])
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    return len(rows)
