# 170 years of one seat: Parramatta, and every contest since 1856

Parramatta has voted at every New South Wales general election since the first, in 1856: 58 general elections and 7
by-elections. With it, every lower house seat contest in Australia since 1856, and the rankings: longest held, closest,
widest and most candidates.

![Parramatta's votes by party family at every contest, in Plotlay](visuals/chart_1_16x9.jpg)

[![Open in Plotlay](https://img.shields.io/badge/Open_in-Plotlay-1d4f91)](https://app.plotlay.io/?example=parramatta-170-years&as=client) Showcase: [getplotlay.com/showcase/parramatta-170-years](https://www.getplotlay.com/showcase/parramatta-170-years/)

![Every contest since 1856 as a dot](visuals/chart_2_16x9.jpg)

## Party families

```
Party families: every party label in Plotlay's election archive grouped into the lineages people know, so a chart
across 170 years has a handful of colours. The grouping (stated on the showcase page):
  Labor                     Labor and Labour in every spelling and branch, Lang Labor, Queensland Labor
  Liberal and forerunners   Free Trade, Anti-Socialist, Liberal Reform, Commonwealth Liberal, Liberal (1909 to 1917),
                            Nationalist, National Labor (1916), the National parties of Queensland and SA (1917 to
                            1923), the Australian National League (SA), United Australia, the NSW Democratic Party of 1943 to
                            1945, Liberal, Liberal and Country League, Liberal National, Country Liberal (NT)
  Country and Nationals     Country, Farmers and Settlers, Victorian Farmers Union, Progressive (NSW 1920 to 1927),
                            Country Progressive, National Country, National, Nationals
  Protectionist             Protectionist (1887 to 1909), Barton's National Federal Party (1898) and the NSW
                            Progressive Party of 1901 to 1904
  Ministerial and Opposition  members grouped by support for the government, before parties
  No party label            contests before party labels were recorded
  Independent, Greens, Other
Only the first label is read where a multi-member seat lists several (they are listed winner by winner).
```

## How it was made

1. `scripts/parramatta.py` reads Parramatta's contests and candidates from the archive and groups each candidate's party
   with `scripts/families.py`.
2. `scripts/every_contest.py` reads every lower house seat contest in every jurisdiction, fills a missing winner from
   the final count where one is held (`scripts/fillwin.py`) and leaves out the 399 since 1856 with no recorded winner.
3. `scripts/rankings.py` works out unbroken runs (broken when a seat misses a general election of its jurisdiction) and
   the closest and widest two-candidate results, each checked against the seat's own figures.
4. The map draws Parramatta at each NSW general election whose boundaries Plotlay holds, from the boundaries in force
   (Plotlay's Historical seats): 1859 to 1891, the town seat of the Electoral Acts 1858 and 1880, and 1894 to 1901, the
   seat proclaimed under the 1893 Act, all drawn by Plotlay from the Acts' schedules and the proclamation; and 1988 on.
   The elections between are left off the map until their boundaries are held.

The scripts read Plotlay's election archive, one folder per jurisdiction (`fed`, `nsw`, `vic`, `qld`, `sa`, `wa`, `tas`,
`nt`, `act`), each with `elections.csv.gz`, `seats.csv.gz`, `candidates/` and `sources.csv.gz`. Download them from
`https://plotlay-data.cjmuldoon.workers.dev/data/v1/au/elections/<jurisdiction>/<file>` into `archive/` (fetch with curl). The `.mjs` scripts build the Plotlay example and run
against a Plotlay checkout (`node scripts/make_example.mjs <plotlay checkout> scripts/<slug>.json`).

## What's here

| File | What |
|---|---|
| [`data/parramatta_contests.csv`](data/parramatta_contests.csv), [`data/parramatta_candidates.csv`](data/parramatta_candidates.csv) | Every Parramatta contest and candidacy |
| [`data/parramatta_families.csv`](data/parramatta_families.csv) | Votes by party family at each contest, with votes cast |
| [`data/every_contest.csv.gz`](data/every_contest.csv.gz) | Every lower house seat contest since 1856 with a recorded winner |
| [`data/rankings.csv`](data/rankings.csv), `data/rank_*.csv`, [`data/two_candidate_results.csv`](data/two_candidate_results.csv) | The rankings and the checked two-candidate results |
| [`data/sources.csv`](data/sources.csv) | Every source of the election archive, with its terms |
| [`seats.ipynb`](seats.ipynb) | Reads the tables back and works out the numbers on the showcase page |
| [`scripts/`](scripts) | The builds and the Plotlay example builder with its map |
| [`visuals/`](visuals) | The charts, the map, the app and the videos |
