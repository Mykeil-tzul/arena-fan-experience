# Interview walkthrough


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
