# Connected worlds in 0.007

## Generations

The default scenario starts with 120 households, 300 residents and three countries. [Generations.java](src/Generations.java) implements a synthetic population. Use this to study assumptions. No country data, demographic fit or causal estimates underpin the model.

Each annual step proceeds in this order.

1. Age each person. Mortality rises with age, illness and food insecurity. Survivors inherit the shared balance. If nobody survives, the net estate leaves the simulation. A home with only minors joins an adult household in the same country if possible.
2. At age 22, some young adults leave with a share of the household's positive wealth. A household may move to a country with a more attractive mix of rents, jobs, food and trust. Moving costs cash. Arrears reduce the chance of leaving.
3. Adults aged 21–40 may have children. Fertility depends on health, hunger and population pressure. The model uses individual probabilities without matching partners. A newborn's origin flag uses household resources per person just before that birth. Initial residents get a separate starting observation. The opportunity goal tracks those born or initially poor.
4. Available workers support grain production and compete for jobs. Wage income starts at 18 and ends at 66. Dependents, jobless people and low-income households get extra weight in transfers. Countries with retirees reserve 19% of transfers for equal pensions. Care for young children and people facing repeated treatment delays can reduce work hours. Healthy older relatives can help. Policy budgets, trade and clinic settings work as in the other connected scenarios. Households pay for food, rent and illness, share a common balance and can carry debt.
5. Update skills, health, trust and family finances. Children facing poverty, illness or hunger learn more slowly by assumption. Skills affect future pay. Below three savings units per person counts as poor. Deaths and births are separate from surviving residents entering or leaving poverty.

Each country has a housing stock. Construction responds to a shortage with a year of delay, and recessions limit new starts. Families sharing space pay less rent but face more illness and school absences. School capacity responds to prior education spending. A missed school year reduces skill growth, and successive missed years reduce it further. Repeated delays in care affect health, mortality and family workloads. All these relationships are assumptions.

**Run 25 years** enacts one policy and computes three other paths from the same initial state. Common annual draws are keyed by resident or household ID. Population changes in one path do not shift everyone else's random sequence. The chart divides poor child-years by total child-years across the full period. The adult count is a snapshot of surviving adults born poor since the start of the run. It excludes those already alive at year zero. Population composition can differ across policies. Later one-year charts hold everything fixed up to the previous year.

The [50-year comparison](test/lifetimes.csv) runs 30 matching seeds for each of four policies. At the end, the education compact had 785 of 1,174 surviving adults born poor above the line. The safety pact had 444 of 1,678. The denominators differ. These numbers reflect assumed economic and demographic rules. They cannot establish real-world policy effects. A separate 125-year stress test alternates policies under extreme settings.

## Fixed populations

Trading coast, Dry frontier, Clinic surge and Rent squeeze retain the earlier equations. There are 300 working-age residents and three countries. Everyone keeps their own savings, skill, employment, hunger, illness and original economic cohort. For the same seed all four connected scenarios start from identical conditions. Use **Change scenario** at year zero to change the seed. Undo replays previous choices and the same events. Runs last for this app session.

## Annual sequence

1. A country's harvest depends on last year's skill and illness, a random yield and drought. Drought cuts production by 40%. Its annual probability starts at 14% or 42% in Dry frontier, rising by 18 percentage points after a dry year. An illness wave has 8.5% probability, or 36% in Clinic surge.
2. Fifteen percent of last year's grain stock spoils. Regions share 0%, 65% (default) or 100% of the smaller of total deficits and surpluses, proportional to each country's shortage or surplus. Use the trade control independently of budget pooling. Price varies inversely with supply, bounded from 0.8 to 2.2 units.
3. Skills, unemployment history, trust, previous illness, missed meals and shocks influence employment. Regions have a 9% chance of recession, rising to 55% if already in one. A recession removes 16 job slots. Last year’s arrears and unemployment reduce vacancies, skills raise them. Eligible workers compete for finite positions in random order. Wages depend on skills and health. Residents out of work have subsistence income. Savings depreciate by 6%. A 23% levy funds public services. Each resident has one claim unit plus two if previously poor, two if currently unemployed and one if previously hungry. Pooled funding and local support use those weights.
4. Each country has 16 single adults living alone, 18 pairs and 12 four-adult households. Each adult keeps 45% of after-tax income and grants. The household shares the rest equally. Savings and debt stay individual.
5. Clinics get 20%, 50% or 80% of safety money. Prevention receives the balance. Capacity starts at 13 and moves 35% toward current funding each year. Visits are limited by both staffing and funding. Missed care counts patients without a visit. Simulated recovery probabilities are 78% with a visit and 16% without. Hunger, injury and illness can raise next year's risk.
6. Independent lotteries assign treatment and food. People buy up to one unit of grain, limited by cash and stocks. Under 0.9 counts as hungry. Regions store up to 20 units for next year.
7. The rent index moves 30% toward a target of 1.62 in Rent squeeze or 1.02 elsewhere, adjusted for local employment. Rent per person is multiplied by 1.17, 1 or 0.91 according to household size. Residents pay food costs first, then other bills and existing arrears with 4% interest. Unpaid balances carry forward up to six units per adult. Excess losses are recorded as write-offs.
8. Poverty means savings below three units. The persistent count requires three consecutive readings, including the initial observation. Entries and exits compare adjacent readings. Poor health and hunger limit learning. Trust responds to harm, hunger, poverty and joblessness.

All parameters are fictional. [Economic equations](src/Economy.java) and [budgets](src/Civilization.java) use simplified accounting. Households are fixed. There are no births, deaths, migration, lenders, rent recipients, international payments or market clearing. Simulated prices and recovery rates provide scenarios for discussion only.

## Decisions under uncertainty

One-year forecasts use 16 draws and an unseen trial zero for the actual year. Each policy gets the same random draws. Five-year projections hold each policy constant for five steps with feedback. Each plotted range spans the 16 path averages. It is neither a confidence interval nor a prediction of a real region. Only one year is enacted at a time.

[Outlook](src/Outlook.java) ranks lower annual burdens first. Counts use the current population, fixed at 300 in the original worlds. Opportunity uses the disadvantaged cohort, fixed at the original lowest 100 in those worlds. Education minimizes the gap from 100% mean skill. Balance is the unweighted mean of these seven rates, so poverty appears both overall and for the starting cohort. Results show pairwise wins against the runner-up. Tiny differences may round away. When scores tie, select a policy manually.

## What changed under stress

[The fixed-policy sweep](test/scenarios.csv) covers 100 matched seeds (500–599), four connected scenarios, four policies and 12 years per run. Each row is an annual average over 1,200 observations using the default controls. In Clinic surge, the safety pact averaged 11.64 missed visits and 117.32 residents in poverty. The federation averaged 40.71 missed visits and 77.45 in poverty. Under independent budgets the Rent squeeze scenario averaged 35.65 people behind on bills, compared with 12.17 in Trading coast. These results reflect the assumed costs and budgets.

To reproduce after running the offline suite, from android/ run

```sh
java -Xmx256m -cp build/check io.github.stepenkoanatoli.aidealai.Scenarios > build/scenarios.csv
diff test/scenarios.csv build/scenarios.csv
```

The separate invariant suite cycles policies for 40 years in each of 400 seeded worlds. It checks all 64,000 one-year alternatives for budget, household cash, debt and grain accounting, treatment limits, cohort counts, bounds, common shocks and deterministic replay. It also checks that drought and clinic stress increase their respective burdens in aggregate. The original three scenarios remain available for replay of published results.
