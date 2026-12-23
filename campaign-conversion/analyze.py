"""Reproduce the seven-day campaign readout. Python standard library only."""
import math
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def simulate(db):
    rng = random.Random(2028)
    variants = ["control", "message"] * 5000
    rng.shuffle(variants)
    db.executescript("""
        CREATE TABLE assignments(user_id INTEGER PRIMARY KEY, variant TEXT);
        CREATE TABLE purchases(user_id INTEGER, day_after_assignment INTEGER);
        CREATE INDEX by_user ON purchases(user_id, day_after_assignment);
    """)
    for user, variant in enumerate(variants):
        db.execute("INSERT INTO assignments VALUES (?, ?)", (user, variant))
        probability = 0.10 if variant == "control" else 0.115
        if rng.random() < probability:
            day = rng.randrange(7)
            db.execute("INSERT INTO purchases VALUES (?, ?)", (user, day))
            if rng.random() < 0.2:
                db.execute("INSERT INTO purchases VALUES (?, ?)", (user, day))
        if rng.random() < 0.05:
            db.execute("INSERT INTO purchases VALUES (?, 8)", (user,))


def main():
    with sqlite3.connect(":memory:") as db:
        simulate(db)
        rows = db.execute((ROOT / "conversion.sql").read_text()).fetchall()
    (_, n0, x0), (_, n1, x1) = rows
    assert n0 == n1 == 5000
    p0, p1 = x0 / n0, x1 / n1
    difference = p1 - p0
    se = math.sqrt(p0 * (1 - p0) / n0 + p1 * (1 - p1) / n1)
    pooled = (x0 + x1) / (n0 + n1)
    null_se = math.sqrt(pooled * (1 - pooled) * (1 / n0 + 1 / n1))
    p_value = math.erfc(abs(difference / null_se) / math.sqrt(2))
    for variant, assigned, converted in rows:
        print(f"{variant}: {converted}/{assigned} = {converted/assigned:.2%}")
    print(f"Difference: {100*difference:.2f} percentage points")
    print(f"95% CI: [{100*(difference-1.96*se):.2f}, {100*(difference+1.96*se):.2f}] pp")
    print(f"Two-sided p-value: {p_value:.4f}")


if __name__ == "__main__":
    main()
