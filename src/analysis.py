"""Build affordability summaries from official Barcelona open data.

Definitions (read before quoting numbers):
- Rent = mean monthly rent of NEW rental contracts whose deposit was lodged
  at INCASÒL in that year (not asking prices, not all sitting tenants).
- Income = estimated disposable household income PER PERSON (€/year, 2023),
  population-weighted from census sections to neighbourhood.
- annual_rent_share_of_income_per_person_pct = 12 * rent_2025 / income_per_person * 100.
  Rent is per dwelling and income is per person, and the years differ
  (2025 vs 2023): it is an illustrative scale, NOT a household rent burden.
- net_income_needed_30pct = rent / 0.30: monthly net HOUSEHOLD income at
  which that rent equals 30% of income (a common rule of thumb, not a law).
"""
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DERIVED = DATA / "derived"
# Neighbourhoods whose mean is dominated by very few / special contracts
# (public housing, new development, tiny stock): keep, but flag everywhere.
VOLATILE = {"Can Peguera", "la Marina del Prat Vermell - AEI Zona Franca",
            "la Clota", "Torre Baró", "Vallbona", "Baró de Viver"}


def read_csv(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pct_change(new, old):
    return round((new / old - 1) * 100, 1)


def income_by_neighbourhood():
    income = read_csv(DATA / "raw" / "income_per_person_2023_by_section.csv")
    pop_rows = read_csv(DATA / "raw" / "population_2023_by_section.csv")
    pop = defaultdict(int)
    for r in pop_rows:  # Seccio_Censal here is district*1000 + section
        pop[(int(r["Codi_Districte"]), int(r["Seccio_Censal"]) % 1000)] += int(r["Valor"])
    agg = defaultdict(lambda: [0.0, 0])
    for r in income:
        key = (int(r["Codi_Districte"]), int(r["Seccio_Censal"]))
        people = pop.get(key, 0)
        a = agg[(r["Nom_Districte"], r["Nom_Barri"])]
        a[0] += float(r["Import_Euros"]) * people
        a[1] += people
    return {barri: {"district": dist, "income_per_person_2023": round(total / people),
                    "population_2023": people}
            for (dist, barri), (total, people) in agg.items() if people}


def build():
    rent = read_csv(DATA / "rent_by_neighbourhood_snapshot.csv")
    income = income_by_neighbourhood()
    rows = []
    for r in rent:
        if r["level"] != "neighbourhood":
            continue
        name = r["territory"]
        inc = income.get(name)
        rent25 = float(r["rent_2025_eur_month"])
        row = {
            "neighbourhood": name, "district": r["district"],
            "rent_2014": float(r["rent_2014_eur_month"]),
            "rent_2019": float(r["rent_2019_eur_month"]),
            "rent_2025": rent25,
            "rent_change_2014_2025_pct": pct_change(rent25, float(r["rent_2014_eur_month"])),
            "rent_change_2019_2025_pct": pct_change(rent25, float(r["rent_2019_eur_month"])),
            "net_household_income_needed_30pct_eur_month": round(rent25 / 0.30),
            "volatile_small_sample": name in VOLATILE,
        }
        if inc:
            row.update(inc)
            row["annual_rent_share_of_income_per_person_pct"] = round(
                12 * rent25 / inc["income_per_person_2023"] * 100, 1)
        rows.append(row)
    rows.sort(key=lambda x: x["rent_2025"], reverse=True)
    return rent, rows


def metro():
    rows = read_csv(DATA / "raw" / "rent_by_municipality_annual.csv")
    by = defaultdict(dict)
    for r in rows:
        if r.get("renda"):
            by[r["nom_territori"]][int(r["any"])] = {
                "rent": float(r["renda"]),
                "contracts": int(float(r["habitatges"])) if r.get("habitatges") else None}
    out = []
    for town, years in by.items():
        if 2025 in years and 2019 in years:
            out.append({"municipality": town, "rent_2019": years[2019]["rent"],
                        "rent_2025": years[2025]["rent"],
                        "change_2019_2025_pct": pct_change(years[2025]["rent"], years[2019]["rent"]),
                        "contracts_2019": years[2019]["contracts"],
                        "contracts_2025": years[2025]["contracts"]})
    return sorted(out, key=lambda x: x["rent_2025"], reverse=True), by


def main():
    DERIVED.mkdir(parents=True, exist_ok=True)
    rent, rows = build()
    fields = list(rows[0].keys())
    with (DERIVED / "affordability_by_neighbourhood.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

    districts = [r for r in rent if r["level"] in ("district", "city")]
    with (DERIVED / "rent_by_district.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["territory", "rent_2014", "rent_2019", "rent_2025",
                    "change_2014_2025_pct", "change_2019_2025_pct",
                    "net_household_income_needed_30pct_eur_month"])
        for r in districts:
            r25 = float(r["rent_2025_eur_month"])
            w.writerow([r["territory"], r["rent_2014_eur_month"], r["rent_2019_eur_month"],
                        r25, pct_change(r25, float(r["rent_2014_eur_month"])),
                        pct_change(r25, float(r["rent_2019_eur_month"])), round(r25 / 0.30)])

    metro_rows, by_town = metro()
    with (DERIVED / "rent_metro_municipalities.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(metro_rows[0].keys()))
        w.writeheader(); w.writerows(metro_rows)

    solid = [r for r in rows if not r["volatile_small_sample"]]
    bcn = by_town["Barcelona"]
    findings = {
        "city_rent_2025": 1134.6, "city_rent_2014": 688.2, "city_rent_2019": 978.8,
        "city_change_2014_2025_pct": pct_change(1134.6, 688.2),
        "city_change_2019_2025_pct": pct_change(1134.6, 978.8),
        "neighbourhoods": len(rows),
        "median_neighbourhood_rent_2025": statistics.median(r["rent_2025"] for r in rows),
        "most_expensive": solid[0], "cheapest_solid": solid[-1],
        "income_range": {
            "min": min(rows, key=lambda r: r.get("income_per_person_2023", 9e9)),
            "max": max(rows, key=lambda r: r.get("income_per_person_2023", 0))},
        "annual_rent_share_range_solid": {
            "min": min(solid, key=lambda r: r["annual_rent_share_of_income_per_person_pct"]),
            "max": max(solid, key=lambda r: r["annual_rent_share_of_income_per_person_pct"])},
        "barcelona_contracts": {str(y): bcn[y] for y in (2019, 2021, 2025) if y in bcn},
        "metro_2025": metro_rows,
        "unmatched_income": [r["neighbourhood"] for r in rows
                             if "income_per_person_2023" not in r],
    }
    (DERIVED / "findings.json").write_text(
        json.dumps(findings, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: findings[k] for k in
                      ("city_change_2014_2025_pct", "median_neighbourhood_rent_2025",
                       "unmatched_income")}, ensure_ascii=False))
    print("most expensive:", solid[0]["neighbourhood"], solid[0]["rent_2025"])
    print("cheapest (solid):", solid[-1]["neighbourhood"], solid[-1]["rent_2025"])
    print("income min/max:", findings["income_range"]["min"]["neighbourhood"],
          findings["income_range"]["min"]["income_per_person_2023"], "/",
          findings["income_range"]["max"]["neighbourhood"],
          findings["income_range"]["max"]["income_per_person_2023"])
    print("annual-rent-share min/max:",
          findings["annual_rent_share_range_solid"]["min"]["neighbourhood"],
          findings["annual_rent_share_range_solid"]["min"]["annual_rent_share_of_income_per_person_pct"], "/",
          findings["annual_rent_share_range_solid"]["max"]["neighbourhood"],
          findings["annual_rent_share_range_solid"]["max"]["annual_rent_share_of_income_per_person_pct"])
    print("Barcelona contracts:", findings["barcelona_contracts"])


if __name__ == "__main__":
    main()
