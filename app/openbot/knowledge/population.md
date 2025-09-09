
# Population Indicators (Milan)

## Concept Overview

**Label:** Population  
**Group:** milan  
**Description:** Set of indicators to analyze Milan's population by citizenship,
gender, age, and other dimensions, with flexible breakdowns. All the indicators
are available at neighborhood level. Data is available for multiple years.
This document provides suggested use cases and example queries to help users and
language models explore relevant demographic indicators and trends.

---

## Available Breakdowns

### Gender

- **Label:** Gender
- **Description:** Distribution of the population by gender.
- **Atomic Indicators:**
  - Males
  - Females

### Age

- **Label:** Age
- **Description:** Distribution of the population by single year of age. '100
  and more' is an aggregate value for people aged 100 or older.
- **Atomic Indicators:** 0, 1, 2, ..., 99, "100 and more"

### Citizenship

- **Label:** Citizenship
- **Description:** Distribution of the population by country of citizenship.
- **Atomic Indicators:** Italy, China, Romania, etc.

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
- **Values:** 1999–2023

---

## Data Sources

- **Title:** Popolazione: residenti per cittadinanza e quartiere (1999-2023)
- **Link:** <https://dati.comune.milano.it/dataset/ds27-popolazione-residenti-cittadinanza-quartiere-serie-storica>
- **Version:** 2024-02-14

---

## Suggested Use Cases

- Analyze the total population distribution by country of citizenship.
- Compare the proportion of different nationalities across city neighborhoods
- Track growth or decline trends for specific countries of origin over time.
- Break down the population by gender and age to identify demographic
  imbalances.
- Identify the age structure of residents.
- Explore the distribution of children, working-age adults, and elderly by
  citizenship or gender.
- Map the concentration of specific nationalities in different areas of the
  city.
- Monitor changes in the foreign resident population by age and gender.
- Assess the impact of migration on the city's demographic profile.

---

## Example Queries

- What is the total population of Milan by citizenship in 2023?
- Show the age distribution of males and females for the last five
  years.
- How many residents of Chinese citizenship live in Milan?
- Give me the trend of Romanian residents in Milan from 2010 to 2023.
- Which neighborhoods have the highest percentage of children (0-9 years old) by
  nationality?
- What is the gender ratio among elderly (80+) in Milan?

---

## Notes for LLMs

- **Atomic Indicators**: When users request data with breakdowns (e.g.,
  "population by gender"), identify the specific atomic indicators that result
  from those breakdowns (e.g., "Males" and "Females"), not the base
  "Population" indicator.
- All breakdowns, territorial granularities, and time ranges can be
  combined to create flexible queries.
- Use the breakdowns to identify the specific atomic indicators needed.
- Use the territorial granularity to select the spatial level of analysis
  (neighborhood).
- Use the time range to select the year(s) of interest.
- Each atomic indicator should be treated as a separate, specific indicator
  with its own characteristics.
