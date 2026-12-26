---
title: Economic Data and Measurement
subject: 0311/economics
order: 7
levels: [3, 6]
sources: [world-bank-wdi, maddison-2023, pwt-11]
further_reading: [ilostat, openstax-macro, owid]
---
# Economic Data and Measurement

Every economic argument eventually rests on numbers: GDP growth, the inflation rate, the unemployment rate, the number of people in poverty. These numbers are not simply "found"; they are built by statisticians using definitions, surveys and many judgement calls. This lesson explains how the main measures are constructed, why international comparisons need purchasing power parities, how index numbers work, where trustworthy data comes from, and how to read economic statistics critically. These skills are useful far beyond economics: they protect you from being misled by any chart or headline.

## How GDP is measured

GDP (lesson 3) is compiled by national statistical offices following an international manual, the **System of National Accounts (SNA)**, maintained jointly by the United Nations, the IMF, the World Bank, the OECD and the European Commission. The 2008 edition has been the standard for many years, and an updated **2025 SNA** has been adopted, which countries will introduce over the following years. Using a shared manual means that GDP in different countries is built in broadly the same way.

Statisticians collect data from business surveys, tax records, government accounts, household surveys and trade records, then estimate GDP by the expenditure, income and output methods. Because the sources are incomplete at first, **early estimates are revised**, sometimes substantially, as more data arrives. A quarter first reported as weak growth may later be revised to a mild fall, or the reverse.

Several features of GDP are worth knowing:

- **Real GDP** is calculated by removing price changes. Many countries now use **chain-linked** measures, which update the price weights each year so that the results do not depend heavily on one distant base year.
- **Imputations**: some things without a market price are estimated. The best-known example is **imputed rent**: homeowners are treated as if they paid rent to themselves, so that GDP does not fall when people switch from renting to owning.
- **The informal economy**: work that is not recorded, such as street trading or cash-in-hand jobs, is hard to capture. Statisticians try to estimate it, but in countries where it is large, GDP is less certain.
- **What GDP leaves out**: unpaid household work and care, leisure, the depletion of natural resources and environmental damage, and how income is distributed. A country can grow while most households see little gain. For this reason, statisticians also publish household income, wealth and distribution measures, and other indicators such as the Human Development Index.

The development of national income accounting owes much to the economist Simon Kuznets, who produced official estimates for the United States in the 1930s and himself warned that national income is not a measure of welfare.

## Measuring inflation: price indexes

A **consumer price index (CPI)** measures the change in the cost of a fixed **basket** of goods and services bought by typical households. The steps are:

1. **Choose the basket and weights**, using household spending surveys: if households spend 15% of their budget on food, food gets about a 15% weight.
2. **Collect prices** for the items in the basket, every month, in many shops and places, and increasingly online.
3. **Compute the cost** of the basket in each period.
4. **Express it as an index**: cost in the current period divided by cost in the base period, times 100.
5. **Inflation** is the percentage change in the index, usually over twelve months.

A CPI that uses base-period quantities is called a **Laspeyres index**; one using current-period quantities is a **Paasche index**. Because consumers switch towards goods whose prices have risen less, a fixed-basket index tends to overstate the true rise in the cost of living. This is **substitution bias**. Other known problems are:

- **Quality change**: a new phone may cost more than last year's but do much more. Statisticians use **quality adjustment** (including statistical "hedonic" methods) to separate price rises from quality gains.
- **New goods**: products that did not exist in the base period enter the basket only with a delay.
- **Outlet substitution**: shifts to cheaper shops or online sellers.

In 1996 a commission chaired by Michael Boskin estimated that the US CPI then overstated inflation by about 1.1 percentage points a year, which led to methodological changes. Other measures include the **GDP deflator** (covering all domestic production rather than a consumer basket) and **core inflation**, which excludes volatile items such as food and energy.

## Measuring unemployment

International standards for labour statistics are set by the **International Labour Organization (ILO)**, and most countries measure unemployment through a **household labour force survey** rather than by counting people who claim benefits. Under the ILO approach:

- A person is **employed** if they did any work for pay or profit during a short reference week, even for one hour.
- A person is **unemployed** if they had no work, were available to start, and had actively looked for work in a recent period, typically the past four weeks.
- Everyone else of working age is **outside the labour force**.

In the United States, the Current Population Survey, run for the Bureau of Labor Statistics, uses a sample of about 60,000 eligible households each month; anyone who did any paid work in the reference week counts as employed, and the unemployed must have searched actively in the previous four weeks.

Because the unemployment rate misses discouraged workers and people working fewer hours than they want, statisticians also publish **labour underutilisation** measures, the **employment-to-population ratio** and the **participation rate**. Counting benefit claimants gives a different and usually lower number, because not every unemployed person is eligible or applies.

## Measuring poverty and inequality

There are two main kinds of poverty measure:

- **Absolute poverty** uses a fixed standard of living, adjusted only for prices. The World Bank's **international poverty line** is the best known. In June 2025 it was set at $3.00 a day per person in 2021 PPP dollars, replacing $2.15 a day in 2017 PPP dollars. Moving to new PPPs and a new line changed the count: the World Bank's estimate for 2022 rose from about 713 million to about 838 million people, not because the world became poorer but because the measuring rod changed. Higher lines of $4.20 and $8.30 a day are used for lower-middle-income and upper-middle-income countries.
- **Relative poverty** compares people with others in their own society. The European Union's main "at risk of poverty" measure, for example, counts people living in households with less than 60% of the national median disposable income, adjusted for household size.

Poverty data come mostly from **household surveys** of income or consumption, which are expensive and are carried out only every few years in many countries. Global estimates must therefore fill gaps with models.

**Inequality** is often summarised by the **Gini coefficient**, which ranges from 0 (everyone has the same income) to 1 (one person has everything); it is often shown as 0 to 100. Other measures include the share of income going to the top 10% or 1%, and ratios such as the income of the top fifth divided by the bottom fifth. Survey data tend to miss the very richest households, so researchers combine surveys with tax records.

## Comparing countries: exchange rates and PPP

To compare incomes across countries we must convert them into one currency. Using **market exchange rates** is simple but misleading, because many goods and especially services cost much less in poorer countries. A haircut or a bus ride may cost a fraction of the price in a low-income country.

**Purchasing power parity (PPP)** exchange rates solve this by asking how much of each currency is needed to buy the same basket of goods and services. The **International Comparison Program (ICP)**, coordinated by the World Bank, collects detailed prices to estimate PPPs. Results for 2021, covering 176 economies, were released on 30 May 2024. Figures expressed in PPP terms are often labelled **international dollars**.

PPP-adjusted figures usually narrow the measured gap between rich and poor countries, because prices are lower in poorer countries. A simple, informal illustration is the **Big Mac index**, published by *The Economist* since 1986, which compares the price of one hamburger around the world. It is a teaching tool, not a serious measure, because one product cannot represent a whole economy.

Each new PPP round can change estimates of poverty and of countries' relative sizes, so it matters which PPP vintage a figure uses.

## Index numbers and growth rates

An **index number** expresses values relative to a base period set equal to 100. Indexes make it easy to compare changes in series with different units.

- **Percentage change** from A to B: (B − A) / A × 100.
- **Rebasing**: to change the base from year X to year Y, divide every value by the value in year Y and multiply by 100.
- **Percentage points versus percent**: if unemployment rises from 6.0% to 8.4%, it rose by 2.4 **percentage points**, which is a 40% **increase** in the rate.
- **Annual growth over several years**: the average yearly rate g that turns a starting value into an ending value over n years satisfies `end / start = (1 + g)^n`, so `g = (end / start)^(1/n) − 1`.
- **Log scales**: charts of long-run GDP often use a logarithmic vertical axis, on which a constant growth rate appears as a straight line.

## Where economic data comes from

Reliable sources tend to be official statistical offices and international organisations that publish their methods. The most widely used international sources include:

- **World Bank World Development Indicators (WDI)**: the World Bank's main collection of development data, covering most countries from 1960, including GDP, poverty, education, health, trade and environment.
- **Maddison Project Database**: long-run estimates of GDP per capita reconstructed by economic historians at the University of Groningen, continuing Angus Maddison's work. The 2023 release covers 169 countries up to 2022, with some series going back many centuries.
- **Penn World Table (PWT)**: a database of national accounts converted with PPPs, with data on output, capital, employment and productivity. Version 11.0, published in October 2025, covers 185 countries up to 2023 and uses the 2021 PPPs.
- **Our World in Data**: an online publication that brings together data from many sources, including those above, with charts and explanations of methods.
- **ILOSTAT**: the ILO's database of labour statistics, including employment, unemployment, wages and working conditions for most countries.

National statistical offices, central banks, the IMF and the OECD publish further data, and services such as the St. Louis Fed's FRED gather many series in one place.

## Reading data critically

Good habits for any statistic or chart:

- **Check the definition.** Is it unemployment by the ILO definition or benefit claims? Absolute or relative poverty? Nominal or real?
- **Check the source and method.** Is it an official agency with published methods? A survey? A model estimate?
- **Check units and base.** Current dollars, constant dollars, PPP dollars? Which base year?
- **Check the scale.** Does a chart's vertical axis start at zero? Is it logarithmic?
- **Check the time frame.** Starting a chart at a peak or trough can make the same data tell opposite stories.
- **Remember revisions and margins of error.** Survey-based figures have sampling error; early GDP numbers change.
- **Per person, not just totals.** A large country can have a large total GDP while its people are relatively poor.
- **Correlation is not causation.** Two series moving together does not show that one causes the other.
- **Compare like with like.** Different countries and years may use different methods.

## Worked examples

**Example 1: Building a CPI.** A basket contains 10 loaves of bread and 5 cinema tickets. In the base year bread costs 2.00 and a ticket 10.00; this year bread costs 2.50 and a ticket 10.50.

1. Base-year cost: 10 × 2.00 + 5 × 10.00 = 20 + 50 = 70.
2. This year's cost of the same basket: 10 × 2.50 + 5 × 10.50 = 25 + 52.50 = 77.50.
3. Index: 77.50 / 70 × 100 ≈ 110.7. Inflation ≈ 10.7%.
4. Suppose households actually switched to 8 loaves and 6 tickets. A Paasche index using these quantities: (8 × 2.50 + 6 × 10.50) / (8 × 2.00 + 6 × 10.00) = 83 / 76 ≈ 1.092, or about 9.2%. Substitution towards the item whose price rose less lowers measured inflation.

**Example 2: Market rates versus PPP.** A country's GDP per capita is 80,000 pesos. The market exchange rate is 8 pesos per dollar, but the PPP rate (the pesos needed to buy what 1 dollar buys in the United States) is 4.

1. At market rates: 80,000 / 8 = $10,000.
2. At PPP: 80,000 / 4 = 20,000 international dollars.
3. Because prices are lower in this country, its people can buy about twice as much as the market-rate figure suggests.

**Example 3: Real wage growth and rebasing.** Nominal wages rise 5% in a year while the CPI rises from 103.0 to 107.12.

1. Inflation: 107.12 / 103.0 − 1 = 4%.
2. Real wage growth: 1.05 / 1.04 − 1 ≈ 0.96%, just under 1%.
3. Rebasing: an index is 120 in 2020 and 150 in 2024 (base 2015 = 100). With 2020 = 100, the 2024 value is 150 / 120 × 100 = 125.

## Common mistakes

- Confusing percentage points with percent changes.
- Comparing incomes across countries at market exchange rates when the question is about living standards.
- Treating GDP as a complete measure of well-being.
- Forgetting that the World Bank's poverty line and PPPs are periodically updated, so counts from different releases are not directly comparable.
- Treating a first GDP estimate or a single survey result as final and exact.
- Reading a chart without checking the axis, units or start date.

## Key terms

- **System of National Accounts**: the international manual for compiling GDP and related accounts.
- **Imputed rent**: the estimated rental value of owner-occupied housing included in GDP.
- **Consumer price index**: an index of the cost of a fixed basket of consumer goods and services.
- **Substitution bias**: the overstatement of cost-of-living increases by a fixed-basket index.
- **Labour force survey**: a household survey used to measure employment and unemployment.
- **Absolute / relative poverty**: poverty measured against a fixed standard / against others in the same society.
- **Gini coefficient**: a summary measure of inequality from 0 (equal) to 1 (maximally unequal).
- **Purchasing power parity**: an exchange rate that equalises the cost of a common basket across countries.
- **International dollar**: a unit with the same purchasing power as a US dollar in the United States in a given year.
- **Index number**: a value expressed relative to a base period set to 100.
- **Percentage point**: the arithmetic difference between two percentages.

## Check yourself

1. Why do statisticians include imputed rent in GDP?
Answer: So that GDP does not change just because people switch between renting and owning, since both provide the same housing services.

2. Why does a fixed-basket CPI tend to overstate the rise in the cost of living?
Answer: Because consumers substitute towards goods whose prices rose less, and the fixed basket does not capture this (as well as quality improvements and new goods).

3. Under ILO standards, is someone who worked two paid hours in the reference week employed or unemployed?
Answer: Employed; any paid work in the reference week, even one hour, counts.

4. Why did the World Bank's count of people in extreme poverty for 2022 rise when it updated the poverty line in 2025?
Answer: Because it moved to 2021 PPPs and a new $3.00 line, changing the measuring standard; it was not because people became poorer.

5. A poverty rate falls from 20% to 15%. Give the change in percentage points and in percent.
Answer: A fall of 5 percentage points, which is a 25% fall in the rate.

6. Why are GDP comparisons at PPP usually more useful for living standards than at market exchange rates?
Answer: PPP accounts for lower prices of many goods and services in poorer countries, so it better reflects what incomes can actually buy.

7. Which source would you use for very long-run GDP per capita estimates, and which for recent labour statistics?
Answer: The Maddison Project Database for long-run GDP per capita; ILOSTAT (or national labour force surveys) for labour statistics.

## Sources and further reading

- [World Bank World Development Indicators](https://datacatalog.worldbank.org/search/dataset/0037712/World-Development-Indicators): browse indicators on GDP, poverty and population, and read each indicator's methodology notes.
- [Maddison Project Database 2023](https://www.rug.nl/ggdc/historicaldevelopment/maddison/releases/maddison-project-database-2023): long-run GDP per capita data and the documentation of how it was reconstructed.
- [Penn World Table 11.0](https://www.rug.nl/ggdc/productivity/pwt/): PPP-based national accounts and productivity data, with user guides.
- [Our World in Data](https://ourworldindata.org): articles explaining poverty lines, PPPs and GDP, with downloadable charts.
- [ILOSTAT labour statistics](https://ilostat.ilo.org): ILO definitions and country data on employment and unemployment.
- [OpenStax, Principles of Macroeconomics 3e](https://openstax.org/details/books/principles-macroeconomics-3e): chapters on measuring GDP, unemployment and inflation.
