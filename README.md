# DemandLab

**When a sale ends, what happens to demand?**

When I studied semiconductor stocks, I would start with an industry trend, trace which companies could earn a profit from it, and ask how much growth the stock price already reflected. One assumption ran through all three steps. I was treating a jump in sales as evidence of lasting demand.

In my earlier work on quantum-dot films, a promising result had to survive a second measurement. I wanted a similar check for sales. Black Friday tablets offered a simple test. If two groups buy and return exactly the same number, can we tell how many tablets people will still be using two months later?

I designed the research question and used AI assistance to build this Python prototype. It separates changes in the timing of purchases from evidence of later use.

## A synthetic experiment

Each scenario starts with 100 tablets sold per week. Sales rise to 150 on Black Friday. A comparison group stays at 100 each week. The four scenarios below are constructed examples. You can change their inputs in [demo.py](demo.py).

| Case | Sales in weeks 1 and 2 | Cumulative extra units through week 2 | Returned | Active during days 61–90 |
| --- | --- | --- | --- | --- |
| A | 80, 70 | 0 | 5 | 120 of 150 (80%) |
| B | 100, 100 | 50 | 5 | 30 of 150 (20%) |
| C | 100, 100 | 50 | 5 | 120 of 150 (80%) |
| D | 100, 100 | 50 | 55 | 70 of 150 (46.7%) |

**Compare B and C.** Identical sales and returns can coexist with very different levels of use. Both activity rates use all 150 tablets sold during the promotion as the denominator. The counts are inputs chosen to illustrate what sales alone leave unknown.

**Compare A and C.** Both have 120 active devices. Only A loses all 50 extra sales over the following two weeks. Customers may have bought earlier than planned, but other explanations could produce the same pattern.

## Run the example

Use Python 3.9 or later. The project uses only the standard library. Run these commands from the repository root.

```sh
python3 -B demo.py
python3 -B -m unittest discover -v
```

The first command prints 16 CSV rows, one per scenario and reporting date. Compare the output with [synthetic.csv](synthetic.csv). The second runs 34 software tests covering 18 sales scenarios, 5 invalid inputs and 11 checks of the extended analysis.

## How the calculation works

[The analysis function](demand.py) replays each scenario using only records released by the end of a specified week. Sales become available weekly. The demo releases the return count in week 6 and the activity count in week 14. An empty CSV field means the measure is unavailable or undefined.

[The calculation functions](metrics.py) subtract comparison sales from promotion-group sales each week, then subtract the average gap in the two weeks before the promotion.

- `lift` is the adjusted difference in the promotion week.
- `net` sums adjusted differences from the promotion through the end of the observation window. It excludes return adjustments.
- `payback` measures how much of a positive lift the subsequent sales pattern offsets. It equals `1 - net / lift`, bounded between 0 and 1. It cannot identify which shoppers moved a purchase forward.

[Sales tests](test_metrics.py) cover revisions, incomplete weeks and invalid data. [Additional tests](test_extension.py) check publication delays, changes of event, empty cohorts and other edge cases.

## Limits and the next test

This prototype assumes the comparison group is suitable. A competing discount, a stockout or a product launch could change the comparison. Device activity alone cannot establish why someone bought a tablet or how much profit the seller earned.

I would next use authorized sales, return and usage data for the same purchase cohorts. With the same information cutoff for both forecasts, I would compare a sales-only model with one that adds usage. The test would be whether usage improves next-quarter gross margin forecasts on later promotions held out of development. These examples provide no evidence about real-world forecasting accuracy or investment returns.
