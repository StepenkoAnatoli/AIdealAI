# Connected worlds in 0.004

There are 300 working-age residents and three countries. Everyone keeps their own savings, skill, employment, hunger, illness and original economic cohort. For the same seed all three connected scenarios start from identical conditions. Use **Change scenario** at year zero to change the seed. Undo replays previous choices and the same events. Runs last for this app session.

## Annual sequence

1. A country's harvest depends on last year's skill and illness, a random yield and drought. Drought cuts production by 40%. Its annual probability starts at 14% or 42% in Dry frontier, rising by 18 percentage points after a dry year. An illness wave has 8.5% probability, or 36% in Clinic surge.
2. Fifteen percent of last year's grain stock spoils. Regions share 25–90% of the smaller of total deficits and surpluses, proportional to each country's shortage or surplus. Greater budget pooling also increases trade by assumption. Price varies inversely with supply, bounded from 0.8 to 2.2 units.
3. Skills, unemployment history, trust, previous illness, missed meals and shocks influence employment. Wages depend on skills and health. Residents out of work have subsistence income. Savings depreciate by 6%. A 23% levy funds public services. Each resident has one claim unit plus two if previously poor, two if currently unemployed and one if previously hungry. Pooled funding and local support use those weights.
4. Half the safety share funds prevention and half buys clinic capacity. Illness can persist, worsened by hunger, injury or a wave. Each region uses a freshly shuffled queue for care and food. Treatment raises assumed recovery from 16% to 78%. Residents consume at most one annual food unit if they can afford it. Under 0.9 counts as hungry. Up to 20 surplus units go into the next year's reserve.
5. Living expenses and shocks reduce savings, floored at zero. Fewer than three units counts as poor. Schooling has diminishing returns and suffers when people are sick or hungry. Trust responds gradually to harm, hunger, poverty and joblessness. Low trust raises next year's risk.

See the [equations](src/Economy.java) and [budgets](src/Civilization.java). The framework deliberately omits births, death, migration, debt, market clearing, international cash settlement, political legitimacy and many other institutions. The values are invented. Combining trade and pooling advantages in the same package makes it impossible to isolate their individual effects from this comparison.

## Decisions under uncertainty

One-year forecasts use 16 draws and an unseen trial zero for the actual year. Each policy gets the same random draws. Five-year projections hold each policy constant for five steps with feedback. Each plotted range spans the 16 path averages. It is neither a confidence interval nor a prediction of a real region. Only one year is enacted at a time.

[Outlook](src/Outlook.java) ranks lower annual burdens first. Counts use a denominator of 300 except opportunity, which looks at the original lowest 100. Education minimizes the gap from 100% mean skill. Balance is the unweighted mean of these seven rates, so poverty appears both overall and for the starting cohort. Results show pairwise wins against the runner-up. Tiny differences may round away. When scores tie, select a policy manually.

## What changed under stress

[The fixed-policy sweep](test/scenarios.csv) covers 100 matched seeds (500–599), three scenarios, four policies and 12 years per run. These are annual averages over 1,200 observations per row. In Dry frontier, the federation averaged 39.55 hungry and 16.97 sick. The safety pact averaged 49.16 hungry and 9.93 sick. In Clinic surge, the education compact raised mean skill to 77.04% but left 60.93 sick on average, compared with 51.27% and 17.76 under the safety pact. These tradeoffs follow from the formulas.

To reproduce after running the offline suite, from android/ run

```sh
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Scenarios > build/scenarios.csv
diff test/scenarios.csv build/scenarios.csv
```

The separate invariant suite cycles policies for 40 years in each of 300 seeded worlds. It checks all 48,000 one-year alternatives for budget and grain conservation, treatment limits, cohort counts, bounds, common shocks and deterministic replay. It also checks that drought and clinic stress increase their respective burdens in aggregate. The original three scenarios remain available for replay of published results.
