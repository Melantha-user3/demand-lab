# DemandLab: is a sales spike real demand?

## Why I started

I like thinking about industries, which companies end up with the profit, and what the stock price already expects. One question kept bugging me. When sales jump during a big promotion, does that mean people really want the product, or did they just buy early, or buy because it was cheap and then never use it?

## What I built

I built a small Python tool with AI help to explore this question on made-up data. In one example, two groups each bought 150 tablets on Black Friday and each returned 5. During days 61–90 after purchase, only 30 tablets in the first group were active, versus 120 in the second. Same sales, very different usage.

The tool compares sales in the promotion group with a control group and uses only data available at each point in the simulation. It passes 34 tests on synthetic data.

## What it can't do yet

Everything so far runs on synthetic data. There is no real usage data, no trained model, and no proof it would have helped any investment decision.

## Next

I plan to try it on past product launches where we already know what happened and count how often it raises a false alarm. This is a long-term project, and I plan to keep improving it one tested step at a time.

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

## How I would check for false alarms

Before replaying a launch, I would define what counts as a signal of lasting demand and how long sales need to stay above the comparison group to confirm it. I would then replay the launch using only the information available on each date. Of the launches flagged for lasting demand, how many lost the sales gain during the follow-up period?

The comparison group matters. A competing discount, a stockout, or a product launch could change the comparison. Device activity alone cannot establish why someone bought a tablet or how much profit the seller earned.
