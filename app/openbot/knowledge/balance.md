# Demographic Balance Indicators (Milan)

## Concept Overview

**Label:** Demographic Balance (Births, Deaths, Registrations, Cancellations)
**Group:** milan
**Description:** Set of demographic balance indicators for Milan: births,
deaths, registrations (immigrants), and cancellations (emigrants). These
indicators provide a comprehensive view of the population dynamics, including
natural growth and migration flows, at the neighborhood level. Data is available
for multiple years and is essential for understanding demographic trends,
planning public services, and evaluating the impact of migration and population
change.

---

## Available Breakdowns

### Balance Type

- **Label:** Balance Type
- **Description:** Type of demographic balance indicator.
- **Atomic Indicators:**
  - Births
  - Deaths
  - Registrations (Immigrants)
  - Cancellations (Emigrants)

---

## Territorial Granularity

### Neighborhood (NIL)

- **Label:** Neighborhood (NIL)
- **Description:** Neighborhoods (Nuclei di Identità Locale, NIL) are 88 local
  areas used for detailed demographic analysis within Milan. Each neighborhood
  is uniquely associated with one of the 9 boroughs (municipi).
  Neighborhood-level data can be aggregated to the borough or city level for
  multi-scale analysis.
- **Values:** e.g. Duomo, Brera, Sarpi, etc.

---

## Time Range

### Year

- **Type:** year
- **Values:** 2003–2023

---

## Data Sources

- **Title:** Caratteristiche demografiche e territoriali dei quartieri
- **Link:** <https://dati.comune.milano.it/dataset/ds205-sociale-caratteristiche-demografiche-territoriali-quartiere>
- **Version:** 2024-05-30
- **Title:** Decessi residenti a Milano (2003-2023)
- **Link:** <https://sisi.comune.milano.it>
- **Version:** 2024-07-09

---

## Suggested Use Cases

- Analyze the natural population growth (births minus deaths) by neighborhood.
- Monitor migration flows by comparing registrations (immigrants) and
  cancellations (emigrants).
- Identify neighborhoods with the highest or lowest birth and death rates.
- Assess the impact of migration on the demographic balance of Milan.
- Support planning for public services (schools, nurseries, elderly care) based
  on demographic trends.
- Study the effects of population change on local infrastructure and social
  policies.

---

## Example Queries

- What is the number of births of Milan in 2023?
- How many deaths were recorded in Milan neighborhoods in 2020?
- Which neighborhoods had the highest net migration (registrations minus
  cancellations) in 2022?
- Show the trend of births and deaths in Milan from 2003 to 2023.
- Compare the number of immigrants and emigrants in Milan over
  the last five years.
- What is the demographic balance (births, deaths, registrations, cancellations)
  in 2021?

---

## Notes for LLMs

- **Atomic Indicators**: When users request data with breakdowns (e.g.,
  "demographic balance by type"), identify the specific atomic indicators that
  result from those breakdowns (e.g., "Births", "Deaths", "Registrations",
  "Cancellations"), not the base "Demographic Balance" indicator.
- All breakdowns, territorial granularities, and time ranges can be
  combined to create flexible queries.
- Use the breakdowns to identify the specific atomic indicators needed.
- Use the territorial granularity to select the spatial level of analysis
  (neighborhood).
- Use the time range to select the year(s) of interest.
- Each atomic indicator should be treated as a separate, specific indicator
  with its own characteristics.
