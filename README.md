# Barcelona Rent Affordability — what neighbourhoods really cost

Open data + a small calculator to answer a practical question with official
figures: **in which Barcelona neighbourhoods can a household actually afford
the average new rental contract, and how has that changed since 2014?**

Built by [Abdullah Fasih](https://github.com/SocAbdul), Data Science student
at UOC, Barcelona. Part of a weekly open-data portfolio series.

Plain-language guide: [Español](docs/guia-asequibilidad-es.md) ·
[Català](docs/guia-assequibilitat-ca.md) · [English](docs/affordability-guide-en.md).

## Headline findings (verified from the sources below)

- Barcelona's mean **new-contract** rent was **€1,134.6/month in 2025**,
  up **64.9% since 2014** (€688.2) and **15.9% since 2019** (€978.8).
- At the common 30%-of-income rule of thumb, the city mean needs a net
  household income of about **€3,782/month**. With €2,200 net, the 30%
  budget (€660) fits the mean rent of only **5 of 73 neighbourhoods**
  (and 3 of those 5 are small/volatile samples).
- The gap between neighbourhoods is 3.4×: **les Tres Torres €2,014** vs
  **Ciutat Meridiana €601** (excluding small-sample outliers such as
  Can Peguera, €395, mostly public housing).
- Income is just as uneven: estimated disposable income per person (2023)
  ranges from **€13,352 in Ciutat Meridiana to €49,219 in les Tres Torres**.
  A year of average rent equals **70.8%** of one person's annual disposable
  income in el Raval, vs **41.1%** in el Putxet i el Farró (illustrative
  scale — rent is per dwelling, income per person; see Limitations).
- Fewer contracts are being signed: **57,158 in 2021 → 30,789 in 2025**
  (−46%) in Barcelona, while the mean rent rose.
- Fastest rises since 2014 (solid samples): Diagonal Mar i el Front
  Marítim del Poblenou **+94.1%**, la Bordeta **+93.9%**, el Poblenou
  **+81.8%**. Cheapest first-ring alternatives in 2025 include Santa Coloma
  de Gramenet (€687), Ripollet (€730) and Montcada i Reixac (€731),
  vs €840 in l'Hospitalet de Llobregat.

## Use the calculator

```bash
python3 src/calculator.py --income 2200                 # where does 30% fit?
python3 src/calculator.py --income 2200 --neighbourhood "Sagrada Familia"
python3 src/calculator.py --budget 900                  # by rent budget
```

## Reproduce everything

```bash
python3 src/download_data.py   # official APIs -> data/raw/
python3 src/analysis.py        # -> data/derived/*.csv + findings.json
python3 -m pytest tests/ -q    # or: python3 -m unittest discover tests
```

No third-party Python packages are needed.

## Data sources (accessed 2026-12-22)

| Data | Source | Licence |
|---|---|---|
| Mean rent by neighbourhood/district, 2014/2019/2025 (snapshot in `data/rent_by_neighbourhood_snapshot.csv`) | Portal Barcelona Dades, Ajuntament de Barcelona, indicator `b37xv8wcjh`; underlying source: Generalitat de Catalunya, Secretaria d'Habitatge, from rental deposits lodged at INCASÒL. Updated 2026-11-03. https://portaldades.ajuntament.barcelona.cat/es/estad%C3%ADsticas/b37xv8wcjh | CC BY 4.0 |
| Mean rent + contract counts by municipality | Generalitat de Catalunya open data, Socrata dataset `qww9-bvhh` (INCASÒL deposits) https://analisi.transparenciacatalunya.cat/d/qww9-bvhh | Open reuse with attribution |
| Disposable household income per person by census section, 2023 | Open Data BCN, `renda-disponible-llars-bcn` (Idescat income account + INE income atlas) | CC BY 4.0 |
| Registered population by census section, 2023 | Open Data BCN, `pad_mdbas_sexe` | CC BY 4.0 |

Definitions: rent is the mean of **new contracts** with deposit lodged at
INCASÒL in the year — not asking prices and not all sitting tenants.
Neighbourhood/district rents use only contracts that could be geolocated;
areas with fewer than six contracts are not published. 2026 figures are
partial-year and deliberately excluded. Income is population-weighted from
census sections to neighbourhood.

## Limitations (honest ones)

- The Portal Barcelona Dades table has no documented public API, so the
  neighbourhood rent file is a dated snapshot (2026-12-22) with its source
  URL; everything else downloads from official APIs. Help automating that
  snapshot is a welcome contribution.
- Rent (2025, per dwelling) and income (2023, per person) differ in year
  and unit: their ratio is an illustrative scale, **not** a household rent
  burden. The 30% line is a rule of thumb, not a legal limit.
- Small neighbourhoods (flagged `volatile_small_sample`) can swing with a
  handful of contracts; treat their means with care.
- Means hide distribution: size, condition and exact street move a real
  flat far from its neighbourhood mean.

## Collaborate

Issues and pull requests welcome — especially: automating the Portal
Barcelona Dades snapshot, adding €/m² and contract counts by neighbourhood,
Catalan/English guide translations, and pilots with neighbourhood
associations, universities or housing advisers who want this in front of
real families. If you work on housing in Barcelona, open an issue and say
what would make this useful for you.

## Licence

Code: MIT (see `LICENSE`). Guides and derived data tables: CC BY 4.0 with
attribution to Abdullah Fasih and the original sources above.
