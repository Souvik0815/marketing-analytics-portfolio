"""Reprice the published simulation while holding buyers and orders fixed."""
import csv
from pathlib import Path
from marketing import CHANNELS, summarize

rows = []
with Path(__file__).with_name("weekly_channels.csv").open() as source:
    for row in csv.DictReader(source):
        rows.append({k: v if k in ("channel", "arm") else int(v)
                     for k, v in row.items()})

for multiplier in (1, 1.25, 1.5, 2, 4):
    repriced = []
    for row in rows:
        extra = (multiplier - 1) * CHANNELS[row["channel"]][2] if row["arm"] == "reminder" else 0
        n, total = row["users"], row["net_cents"]
        # Apply the price change to each assigned user, including nonbuyers.
        repriced.append(dict(row, net_cents=total - n * extra,
                             net_squared=row["net_squared"] - 2 * extra * total + n * extra**2))
    print(f"Contact price: {multiplier:g}x baseline")
    for channel in ("overall", *CHANNELS):
        group = repriced if channel == "overall" else [r for r in repriced if r["channel"] == channel]
        print(channel, summarize(group))
