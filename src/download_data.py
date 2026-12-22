"""Download official open data used by this project (stdlib only).

Sources (all CC BY 4.0 / open reuse with attribution, accessed 2026-12-22):
1. Open Data BCN (Ajuntament de Barcelona), CKAN datastore API:
   - renda-disponible-llars-bcn: disposable household income per person (€/year)
     by census section, 2023 (Idescat income account + INE income atlas).
   - pad_mdbas_sexe: registered population by sex and census section, 2023.
2. Generalitat de Catalunya open data (Socrata qww9-bvhh): mean rent and number
   of rental contracts with deposit lodged at INCASÒL, by municipality.
   We keep annual (gener-desembre) rows for Barcelona and first-ring towns.

The neighbourhood rent snapshot in data/rent_by_neighbourhood_snapshot.csv comes
from Portal Barcelona Dades (Ajuntament), indicator b37xv8wcjh, source
Generalitat/INCASÒL, CC BY 4.0, updated 2026-11-03, accessed 2026-12-22.
That portal exposes no documented public API, so the snapshot is committed
with its source URL for manual verification.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
HEADERS = {"User-Agent": "barcelona-rent-affordability/0.1 (open-data research)"}
CKAN = "https://opendata-ajuntament.barcelona.cat/data/api/3/action"
SOCRATA = "https://analisi.transparenciacatalunya.cat/resource/qww9-bvhh.json"
METRO = ["Barcelona", "Hospitalet de Llobregat, l'", "Badalona",
         "Santa Coloma de Gramenet", "Sant Adrià de Besòs", "Cornellà de Llobregat",
         "Esplugues de Llobregat", "Sant Just Desvern", "Prat de Llobregat, el",
         "Gavà", "Castelldefels", "Sant Cugat del Vallès", "Cerdanyola del Vallès",
         "Montcada i Reixac", "Ripollet", "Sant Feliu de Llobregat"]


def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def ckan_resource_id(dataset, name_prefix):
    pkg = get_json(f"{CKAN}/package_show?id={dataset}")["result"]
    for res in pkg["resources"]:
        if res["name"].startswith(name_prefix) and res["format"] == "CSV":
            return res["id"]
    raise LookupError(f"No CSV resource {name_prefix} in {dataset}")


def ckan_datastore_all(resource_id):
    rows, offset = [], 0
    while True:
        q = urllib.parse.urlencode(
            {"resource_id": resource_id, "limit": 5000, "offset": offset})
        result = get_json(f"{CKAN}/datastore_search?{q}")["result"]
        rows.extend(result["records"])
        if len(rows) >= result["total"] or not result["records"]:
            return rows
        offset += len(result["records"])


def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"{path.relative_to(ROOT)}: {len(rows)} rows")


def main():
    income = ckan_datastore_all(
        ckan_resource_id("renda-disponible-llars-bcn", "2023"))
    write_csv(RAW / "income_per_person_2023_by_section.csv", income,
              ["Any", "Codi_Districte", "Nom_Districte", "Codi_Barri",
               "Nom_Barri", "Seccio_Censal", "Import_Euros"])

    pop = ckan_datastore_all(ckan_resource_id("pad_mdbas_sexe", "2023"))
    write_csv(RAW / "population_2023_by_section.csv", pop,
              ["Data_Referencia", "Codi_Districte", "Nom_Districte",
               "Codi_Barri", "Nom_Barri", "Seccio_Censal", "Valor", "SEXE"])

    names = ",".join("'" + n.replace("'", "''") + "'" for n in METRO)
    q = urllib.parse.urlencode({
        "$where": f"periode='gener-desembre' AND nom_territori IN ({names})",
        "$order": "nom_territori,any", "$limit": 5000})
    rent = get_json(f"{SOCRATA}?{q}")
    write_csv(RAW / "rent_by_municipality_annual.csv", rent,
              ["ambit_territorial", "codi_territorial", "nom_territori",
               "any", "periode", "habitatges", "renda", "tram_preus"])


if __name__ == "__main__":
    main()
