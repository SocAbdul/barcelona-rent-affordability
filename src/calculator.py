"""Rent affordability calculator (no dependencies).

Examples:
  python3 src/calculator.py --income 2200
  python3 src/calculator.py --income 2200 --neighbourhood "el Carmel"
  python3 src/calculator.py --budget 900

Income = monthly NET household income. The 30% line is a rule of thumb,
not a legal limit. Rents are 2025 means of new contracts (INCASÒL deposits):
a specific flat can cost far more or less.
"""
import argparse
import csv
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "data" / "derived" / "affordability_by_neighbourhood.csv"


def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower())
                   if not unicodedata.combining(c)).strip()


def load():
    with TABLE.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def share_of_income(rent, income):
    if income <= 0:
        raise ValueError("income must be positive")
    return rent / income * 100


def max_rent(income, pct=30.0):
    return income * pct / 100


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--income", type=float, help="monthly net household income (€)")
    p.add_argument("--budget", type=float, help="max monthly rent (€)")
    p.add_argument("--neighbourhood", help="check one neighbourhood by name")
    p.add_argument("--pct", type=float, default=30.0, help="income share rule (default 30)")
    args = p.parse_args()
    rows = load()
    budget = args.budget or (max_rent(args.income, args.pct) if args.income else None)
    if args.neighbourhood:
        match = [r for r in rows if norm(args.neighbourhood) in norm(r["neighbourhood"])]
        if not match:
            raise SystemExit(f"No neighbourhood matching {args.neighbourhood!r}")
        for r in match:
            rent = float(r["rent_2025"])
            line = f"{r['neighbourhood']} ({r['district']}): mean new-contract rent 2025 = {rent:.0f} €/month"
            if args.income:
                line += f" = {share_of_income(rent, args.income):.1f}% of your net household income"
            print(line)
        return
    if budget is None:
        p.error("give --income or --budget (or --neighbourhood)")
    within = [r for r in rows if float(r["rent_2025"]) <= budget]
    print(f"Budget: {budget:.0f} €/month"
          + (f" ({args.pct:.0f}% of {args.income:.0f} € net)" if args.income else ""))
    print(f"Neighbourhoods whose 2025 mean new-contract rent fits: "
          f"{len(within)} of {len(rows)}")
    for r in sorted(within, key=lambda x: float(x["rent_2025"])):
        flag = "  [small/volatile sample]" if r["volatile_small_sample"] == "True" else ""
        print(f"  {float(r['rent_2025']):7.0f} €  {r['neighbourhood']} ({r['district']}){flag}")


if __name__ == "__main__":
    main()
