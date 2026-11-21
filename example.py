"""RecycleInMe scrap trade leads -> CSV + a quick market read.

Live run (paid Apify actor, needs a token):
    python example.py --token <YOUR_APIFY_TOKEN> --terms copper "aluminium ubc" --types sellOffers buyOffers

Offline, on a saved dataset (e.g. the bundled sample.json):
    python example.py --from-json sample.json
"""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict

ACTOR = "rel8ble/recycleinme-scraper"


def fetch(token, types, terms, countries, max_rows, verified_only):
    from apify_client import ApifyClient

    client = ApifyClient(token)
    run = client.actor(ACTOR).call(run_input={
        "listingTypes": types,
        "searchTerms": terms,
        "countries": countries or [],
        "maxResultsPerSearch": max_rows,
        "withEmailOnly": True,
        "verifiedOnly": verified_only,
    })
    return list(client.dataset(run["defaultDatasetId"]).iterate_items())


def tons(row):
    """Best-effort quantity in metric tons, or None ("On Request", missing...)."""
    m = re.search(r"[\d,.]+", str(row.get("quantity") or ""))
    if not m:
        return None
    try:
        value = float(m.group().replace(",", ""))
    except ValueError:
        return None
    unit = f"{row.get('quantity')} {row.get('unit') or ''}".lower()
    if "kg" in unit:
        return value / 1000
    return value if ("ton" in unit or "mt" in unit) else None


def save_csv(rows, path):
    cols = ["recordType", "searchTerm", "subcategory", "offerTitle", "quantity", "unit",
            "offerCity", "offerCountry", "companyName", "companyType", "rimVerified",
            "membership", "email", "phone", "website", "postedMonth"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def report(rows):
    print(f"{len(rows)} rows")
    print("\nRows per type:", dict(Counter(r["recordType"] for r in rows)))

    print("\nOffers by loading/delivery country:")
    for country, n in Counter(r.get("offerCountry") or "?" for r in rows).most_common(8):
        print(f"  {country:24} {n}")

    print("\nMaterials:")
    for mat, n in Counter(r.get("subcategory") or "?" for r in rows).most_common(8):
        print(f"  {mat:24} {n}")

    sized = sorted((r for r in rows if tons(r)), key=tons, reverse=True)
    print("\nBiggest lots (MT):")
    for r in sized[:5]:
        print(f"  {tons(r):>8,.0f}  {r['subcategory'][:18]:18} {r.get('offerCountry') or '?':16} {r['companyName']}")

    verified = [r for r in rows if r.get("rimVerified")]
    print(f"\nRecycleInMe-verified companies: {len(verified)} of {len(rows)}")
    for r in verified[:5]:
        print(f"  {r['companyName'][:38]:38} {r.get('companyType') or '':10} {r.get('offerCountry') or ''}")

    # Seller/buyer pairing: only meaningful when both offer types were scraped.
    sides = defaultdict(lambda: {"sellOffer": 0, "buyOffer": 0})
    for r in rows:
        if r["recordType"] in ("sellOffer", "buyOffer"):
            sides[(r["searchTerm"].lower(), r.get("offerCountry") or "?")][r["recordType"]] += 1
    both = {k: v for k, v in sides.items() if v["sellOffer"] and v["buyOffer"]}
    if both:
        print("\nCountries with both sellers and buyers of the same material:")
        for (mat, country), v in sorted(both.items()):
            print(f"  {mat:14} {country:22} sell {v['sellOffer']:3}  buy {v['buyOffer']:3}")
    else:
        print("\nNo buy offers in this data; add --types sellOffers buyOffers to pair the two sides.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token")
    ap.add_argument("--from-json")
    ap.add_argument("--types", nargs="+", default=["sellOffers"],
                    help="sellOffers buyOffers suppliers buyers")
    ap.add_argument("--terms", nargs="+", default=["copper"])
    ap.add_argument("--countries", nargs="*")
    ap.add_argument("--max", type=int, default=50, help="rows per search, 0 = all")
    ap.add_argument("--verified-only", action="store_true")
    ap.add_argument("--out", default="recycleinme_leads.csv")
    a = ap.parse_args()

    if a.from_json:
        with open(a.from_json, encoding="utf-8") as f:
            rows = json.load(f)
    elif a.token:
        rows = fetch(a.token, a.types, a.terms, a.countries, a.max, a.verified_only)
    else:
        ap.error("pass --token <YOUR_APIFY_TOKEN> or --from-json <file>")

    save_csv(rows, a.out)
    report(rows)
    print(f"\nSaved {a.out}")


if __name__ == "__main__":
    main()
