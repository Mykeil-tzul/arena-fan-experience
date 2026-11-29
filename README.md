# Arena Fan Experience

How many fans who start a mobile concession order actually finish it, and where should the arena team look first when orders fall through?

I wanted a portfolio project that connected three things I care about: basketball, the checkout experience, and making numbers useful to someone who has to decide what to fix. The demo is inspired by a game-night arena app. All events are simulated. There is no Hawks, State Farm Arena, Visa or customer data in this repository.

## See it in action

The [dashboard](reports/index.html) is a standalone HTML file. Download the repository and open that file in a browser to use the game, device and load filters. [Funnel data](reports/funnel.csv) and [run totals](reports/summary.json) are included.

Run the project locally with Python 3.10 or newer. It uses only the standard library.

```bash
python build_dashboard.py
python build_dashboard.py --games 3 --sessions-per-game 1000 --seed 42 --output local-output
```

The first command regenerates the checked-in example. The second is a small run you can change without replacing that example. Open the relevant `index.html` after either command.

## What the demo shows

The default run creates **120,000 sessions**, **272,621 log events** and **24 fictional games**. Of the **97,346** sessions that open a menu, **64,542** add an item, **54,312** start checkout, and **41,338** complete an order. That’s **42.5%** menu-to-order conversion and **76.1%** checkout-to-order completion across the simulation.

| Device | Load | Checkout starts | Completed orders | Completion |
| --- | --- | ---: | ---: | ---: |
| iOS | Off-peak | 19,061 | 16,257 | 85.3% |
| iOS | Peak | 11,909 | 8,708 | 73.1% |
| Android | Off-peak | 14,585 | 11,780 | 80.8% |
| Android | Peak | 8,757 | 4,593 | 52.4% |

Peak Android checkout is where I’d look first for a targeted issue. Its completion rate drops roughly **28 percentage points** against off-peak Android. The menu-to-cart step loses more sessions in absolute numbers across the full funnel. Those are different prioritization lenses. Some menu browsing is expected. A device-specific loss after someone starts checkout is easier to tie to a concrete investigation.

The weaker peak Android checkout is deliberately programmed into the simulator. The dashboard recovers that signal. It does not identify the cause of a real-world checkout issue or measure revenue impact.

## How the project works

1. **Create sessions.** In [build_dashboard.py](build_dashboard.py), `simulate_game` assigns a platform and load band to each fictional session. A fixed seed makes repeated runs comparable. The denominator for all sessions includes fans who never open the menu.
2. **Create events.** The simulator writes a timestamp in seconds from session start for each step reached. It occasionally emits a second copy of an interaction at a later timestamp to represent retries. It stops creating funnel events when a fan drops out.
3. **Load SQLite.** The sessions table holds one row per visit. The events table holds one row per interaction with a foreign key back to the session. The event key includes session ID, event name and time. The raw log is generated in memory and the saved exports are aggregate counts.
4. **Compute the ordered funnel.** [funnel.sql](funnel.sql) uses the earliest menu open, then the earliest subsequent add, then the earliest checkout after the add, then the earliest order after checkout. A session must complete every earlier step and timestamps must increase. Each step counts a session once. A cart event recorded before the corresponding menu open and an order without an eligible checkout get excluded from those steps.
5. **Publish the aggregates.** The build checks that each segment’s counts can only stay flat or decrease as it progresses through the funnel. It writes one CSV row per game, device and load band, plus a JSON summary.
6. **Make the filters work offline.** [dashboard.html](dashboard.html) embeds the aggregate rows into the generated report. The browser filters those rows and adds counts before dividing. For example, checkout completion is orders divided by checkout starts. Averaging individual game percentages would give a slow game the same weight as a busy game.

### Event and output definitions

| Field | Meaning |
| --- | --- |
| `session_id` | Synthetic visit identifier. The funnel is scoped to one visit. |
| `game_id` | Fictional event label, such as Game 07. |
| `device` | iOS or Android. |
| `load_band` | Simulated peak or off-peak period. |
| `event_name` | Menu open, cart add, checkout start or order completed. |
| `second_in_session` | Time elapsed since that session began. |
| `funnel.csv` | Count of sessions that reached each ordered step per segment. |

## What I’d propose to an arena team

First, check whether checkout attempts are missing telemetry and compare errors and checkout latency for the same periods and platforms. Then, if the issue reproduces, test a less failure-prone checkout flow on eligible peak-period users. I’d randomize by a stable fan identifier for a real experiment and keep everyone’s assigned experience consistent across visits.

The primary experiment metric would be completed orders per eligible assigned session, defined before assignment. I’d use checkout completion as a diagnostic and monitor duplicate charges, order errors and latency as guardrails. The dashboard itself reports the observational session funnel. It does not estimate what would happen after a change.

## Interview walkthrough

**Start with the business question.** “A fan has a short window to place an order at a game. I wanted to see which part of that journey was losing orders and whether it happened to everybody.”

**Demo.** Open the dashboard. Look at all games, switch to Android and Peak, then compare those counts with Off-peak. Open `funnel.sql` and explain why the query requires a strictly later timestamp.

**Explain one trade-off.** “SQLite let me demonstrate the event logic and test it locally. On a live product I’d use durable event ingestion, define a stable event ID to deduplicate retries across systems, and validate the order against the payments or fulfillment system.”

| If asked | What to explain |
| --- | --- |
| Why does 52.4% matter? | 4,593 of 8,757 qualifying peak Android checkout sessions finished. Both the rate and its denominator matter. |
| Can you tell why Android is lower? | The simulation sets a lower probability. On real data, compare latency, error codes, versions and payment outcomes, then reproduce and test. |
| Why do you count sessions instead of events? | Retries can create multiple events. The analysis is about whether a visit progressed through each step. |
| What data would you add next? | Checkout timing, retry and error codes, app version, and a joinable order outcome without payment-card details. |

**Make it yours before an interview.** Change the peak Android checkout probability from `.53` to `.65`, rerun into `local-output`, and explain which metric changes and which earlier stages should stay broadly similar. The initial implementation and documentation were prepared with AI assistance. Use the walkthrough to practice describing what you ran, checked and changed yourself.
