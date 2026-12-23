# Marketing campaign analytics

## Should the team scale its reminder campaign?

This portfolio simulation covers 48,000 assigned users across eight weekly cohorts and three channels. The randomized comparison is reminder versus holdout **within** each channel and week. Channel membership itself is not randomized. All inputs, costs and outcomes are synthetic.

| Segment | Seven-day conversion lift (percentage points, 95% CI) | Incremental net margin per assigned user (cents, 95% CI) |
|---|---:|---:|
| Overall | 1.21 [0.66, 1.76] | +3.39 [−1.60, 8.38] |
| Email | 1.20 [0.25, 2.15] | +8.67 [−0.04, 17.38] |
| Push | 1.42 [0.56, 2.29] | +10.50 [2.71, 18.29] |
| SMS | 1.01 [−0.01, 2.04] | −8.99 [−18.32, 0.34] |

**Decision.** Purchases increased, but the overall interval for incremental margin spans zero. In this scenario, prioritize a fresh push-channel test before expanding spend. SMS illustrates why conversion alone can mislead: its 18-cent contact cost outweighs the estimated gain in purchase margin. Channel intervals are exploratory and unadjusted for multiple comparisons.

**Measurement.** Each arm has 1,000 users per week and channel. Count a buyer once for days 0–6, retain nonbuyers, and include eligible repeat purchases in margin. Deduct contact costs from the reminder group. Report differences of user means with large-sample 95% intervals using independent-arm variance estimates. Pooling uses the balanced simulated channel mix. Costs exclude fixed overhead; refunds, opt-outs and real-world delivery effects are outside the simulation.

**Reproduce.** Run `python marketing.py` with Python 3. It creates a local SQLite experiment, executes [the cohort query](marketing.sql), checks denominators and order totals, and writes [the weekly report](weekly_channels.csv). The CSV contains revenue contribution net of contact cost in cents plus sufficient statistics for uncertainty estimates.

## How much can contact prices rise?

Run `python sensitivity.py` from this folder to reprice the published weekly report. Each scenario raises all three channel prices by the same percentage and holds assignments and purchases fixed. Conversion therefore stays constant. The script recalculates net margin and its 95% interval from the adjusted user-level first and second moments.

| Price multiplier | Overall incremental cents per assigned user (95% CI) | Push | SMS |
|---|---:|---:|---:|
| 1× | +3.39 [−1.60, 8.38] | +10.50 | −8.99 |
| 1.25× | +1.64 [−3.35, 6.63] | +10.25 | −13.49 |
| 1.5× | −0.11 [−5.10, 4.88] | +10.00 | −17.99 |
| 2× | −3.61 [−8.60, 1.38] | +9.50 | −26.99 |
| 4× | −17.61 [−22.60, −12.61] | +7.50 | −62.99 |

With the equal channel mix, baseline contact cost averages 7 cents. A rise of roughly 48% consumes the estimated 3.39-cent incremental margin. This is a point-estimate threshold; profitability is uncertain even at baseline. At double prices, pause an all-channel expansion and test push separately: its estimated margin is +9.50 cents [1.71, 17.29], while SMS is −26.99 cents [−36.32, −17.66]. At four times the price, even the push interval includes zero. These exploratory scenarios concern synthetic data and do not predict behavioral responses to changes in channel mix.

---

## Earlier single-channel exercise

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
