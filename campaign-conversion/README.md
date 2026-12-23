# Does a reminder change seven-day purchase conversion?

A reproducible marketing analytics exercise with simulated users and purchases. The input probabilities are deliberately set to 10% for control and 11.5% for the reminder. The simulation illustrates how sampling uncertainty affects a decision. It contains no PayPal or customer data.

## Design

Assign 10,000 eligible users equally at random. The primary outcome is at least one purchase in the first seven days after assignment. Analyze everyone as assigned after the window closes, including users who never purchase. Count repeat orders once per user and exclude late purchases. Use a two-sided test at the 5% level with one planned readout.

## Results

| Group | Assigned | Converted | Conversion |
|---|---:|---:|---:|
| Control | 5,000 | 512 | 10.24% |
| Reminder | 5,000 | 578 | 11.56% |

The observed difference is **1.32 percentage points**, with a 95% confidence interval of **0.10 to 2.54 points** (unpooled normal approximation). The pooled two-proportion test gives p = 0.0342. The two rates describe synthetic observations from a deliberately specified effect.

## Decision

Suppose the team needs a lift of at least **1 percentage point** to cover campaign costs. The point estimate clears that threshold, but the lower confidence bound does not. For a real launch decision, agree on the economic threshold with marketing, power a fresh experiment for the decision, and monitor unsubscribes and refunds. This exercise only measures conversion.

## Reproduce

Run `python analyze.py` from this folder with Python 3. The script uses a fixed seed and an in-memory SQLite database. The metric definition is in [conversion.sql](conversion.sql).
