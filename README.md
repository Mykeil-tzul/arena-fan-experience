# Arena Fan Experience

[Open the dashboard](https://mykeil-tzul.github.io/arena-fan-experience/)

**Where do fans stop when ordering concessions on their phones?** This project follows a fictional game-night order from opening a menu to completing checkout. It connects basketball, the customer experience and practical SQL analysis.

All sessions are simulated. There is no arena, team, Visa or customer data, and no measured business impact.

## Try it

1. View all games, then select **Android** and **Peak**.
2. Compare the selected funnel with the device/load table.
3. Change **Hypothetical checkout completion** to see the arithmetic behind an improvement scenario. This is not an experiment result or a revenue forecast.
4. Download [funnel counts](reports/funnel.csv) or inspect [the run summary](reports/summary.json).

## What the example shows

The default run contains **120,000 fictional sessions**, **272,621 events** and **24 games**. Of 97,346 menu-opening sessions, 41,338 complete an order: roughly **42.5%**. Checkout-to-order completion is about **76.1%**.

| Device | Off-peak completion | Peak completion |
| --- | ---: | ---: |
| iOS | 85.3% | 73.1% |
| Android | 80.8% | 52.4% |

The weaker peak Android outcome is deliberately programmed into the simulator. Finding it verifies that the dashboard can recover that pattern; it does not identify the cause of a real checkout problem.

## What the SQL gets right

A session counts once at each step. The query requires a menu open, a later cart addition, a later checkout, and then a later order. Retries do not inflate the funnel. Out-of-order events and incomplete chains are excluded from later steps.

Filters sum the underlying counts before dividing. Averaging game-level percentages would give quiet and busy games equal influence. The bars use menu-opening sessions as their denominator; they do not represent all arena visitors.

## Run and test

Python 3.10 or newer; no external Python packages are required.

```sh
python build_dashboard.py
python build_dashboard.py --games 3 --sessions-per-game 1000 --seed 42 --output local-output
python -m unittest discover -s tests -v
```

Open `reports/index.html` locally or use the live link. The HTML works offline. Tests exercise retries, repeated orders, missing stages, equal timestamps, incorrect event order and reproducible output. GitHub Actions runs tests and rebuilds the dashboard before publishing.

## What I would do with real data

Check telemetry completeness, latency, errors, app versions and verified order outcomes first. Then test a specific change using stable assignments and a metric defined before the experiment. Monitor duplicate charges and order failures as guardrails.

The current log uses synthetic event times rather than globally unique event IDs. A live system needs durable ingestion, deduplication across systems and reconciliation with fulfillment or payment outcomes. [SQL query](funnel.sql) · [Interview walkthrough](INTERVIEW.md). Initial implementation and documentation used AI assistance.
