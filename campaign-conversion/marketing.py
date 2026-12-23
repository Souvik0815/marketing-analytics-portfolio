"""Synthetic marketing experiment and channel economics. Run: python marketing.py"""
import csv
import math
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Baseline purchase probability, treatment increment, cost per contact in cents.
CHANNELS = {"email": (.10, .012, 2), "push": (.08, .009, 1), "sms": (.12, .014, 18)}


def simulate(db):
    rng = random.Random(4402)
    db.executescript("""
        CREATE TABLE assignments(id INTEGER PRIMARY KEY, week, channel, arm, contact_cost);
        CREATE TABLE purchases(id INTEGER, day INTEGER, margin INTEGER);
        CREATE INDEX purchase_time ON purchases(id,day);
    """)
    user = 0
    for week in range(1, 9):
        for channel, (base, lift, cost) in CHANNELS.items():
            arms = ["holdout", "reminder"] * 1000
            rng.shuffle(arms)
            for arm in arms:
                user += 1
                treated = arm == "reminder"
                db.execute("INSERT INTO assignments VALUES(?,?,?,?,?)",
                           (user, week, channel, arm, cost if treated else 0))
                if rng.random() < base + lift * treated:
                    db.execute("INSERT INTO purchases VALUES(?,?,?)",
                               (user, rng.randrange(7), rng.randint(400, 1200)))
                    if rng.random() < .12:
                        db.execute("INSERT INTO purchases VALUES(?,?,?)", (user, 6, 500))
                if rng.random() < .03:
                    db.execute("INSERT INTO purchases VALUES(?,?,?)", (user, 8, 800))


def summarize(rows):
    estimates = []
    for arm in ("holdout", "reminder"):
        selected = [r for r in rows if r["arm"] == arm]
        n, buyers, net, squared = (sum(r[k] for r in selected)
                                   for k in ("users", "buyers", "net_cents", "net_squared"))
        rate, value = buyers / n, net / n
        estimates.append((rate, value, rate*(1-rate)/n,
                          (squared-n*value**2)/(n*(n-1))))
    a, b = estimates
    lift, profit = b[0]-a[0], b[1]-a[1]
    conversion_error = 1.96*math.sqrt(a[2]+b[2])
    profit_error = 1.96*math.sqrt(a[3]+b[3])
    return (f"{100*lift:.2f} pp [{100*(lift-conversion_error):.2f}, "
            f"{100*(lift+conversion_error):.2f}] | {profit:+.2f} cents "
            f"[{profit-profit_error:.2f}, {profit+profit_error:.2f}]")


def main():
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        simulate(db)
        rows = db.execute((ROOT/"marketing.sql").read_text()).fetchall()
        assert len(rows) == 48 and all(r["users"] == 1000 for r in rows)
        assert sum(r["orders"] for r in rows) == db.execute(
            "SELECT COUNT(*) FROM purchases WHERE day BETWEEN 0 AND 6").fetchone()[0]
    with (ROOT/"weekly_channels.csv").open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(rows[0].keys())
        writer.writerows(rows)
    for channel in ["overall", *CHANNELS]:
        group = rows if channel == "overall" else [r for r in rows if r["channel"] == channel]
        print(channel, summarize(group))


if __name__ == "__main__":
    main()
