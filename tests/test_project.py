import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from analysis import pct_change  # noqa: E402
from calculator import max_rent, norm, share_of_income  # noqa: E402


def rows(path):
    with (ROOT / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_snapshot_covers_city_districts_neighbourhoods():
    snap = rows("data/rent_by_neighbourhood_snapshot.csv")
    assert sum(r["level"] == "neighbourhood" for r in snap) == 73
    assert sum(r["level"] == "district" for r in snap) == 10
    city = [r for r in snap if r["level"] == "city"][0]
    assert float(city["rent_2025_eur_month"]) == 1134.6


def test_derived_table_complete_and_sorted():
    derived = rows("data/derived/affordability_by_neighbourhood.csv")
    assert len(derived) == 73
    rents = [float(r["rent_2025"]) for r in derived]
    assert rents == sorted(rents, reverse=True)
    assert all(r["income_per_person_2023"] for r in derived)
    assert derived[0]["neighbourhood"] == "les Tres Torres"


def test_calculator_math():
    assert max_rent(2200) == 660
    assert round(share_of_income(1107, 2200), 1) == 50.3
    assert norm("la Sagrada Família") == "la sagrada familia"
    assert pct_change(1134.6, 688.2) == 64.9
