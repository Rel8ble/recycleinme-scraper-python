# RecycleInMe scraper in Python: scrap metal buyers, sellers and trade leads as JSON / CSV

Get RecycleInMe.com scrap **sell offers, buy offers, supplier and buyer directories** as clean rows (material, quantity, loading port, company, e-mail, phone, website, verified flag) from Python or Node, by keyword and country. No login, no browser.

> I built this actor; it's a paid tool on Apify. Store page: https://apify.com/rel8ble/recycleinme-scraper

Full walkthrough on dev.to: [Finding scrap metal buyers and sellers by material and country with Python](https://dev.to/rel8ble/finding-scrap-metal-buyers-and-sellers-by-material-and-country-with-python-1c82)

## Quick start (Python)

```bash
pip install -r requirements.txt
```

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("rel8ble/recycleinme-scraper").call(run_input={
    "listingTypes": ["sellOffers", "buyOffers"],
    "searchTerms": ["copper", "aluminium ubc", "hms 1&2"],
    "countries": ["India"],
    "maxResultsPerSearch": 50,
    "withEmailOnly": True,
})

for o in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(o["recordType"], o["subcategory"], o["quantity"], o["offerCountry"], o["companyName"], o["email"])
```

## Node

```javascript
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/recycleinme-scraper').call({
    listingTypes: ['buyers'], searchTerms: ['pet'], countries: ['India'], verifiedOnly: true,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.length, 'verified PET buyers in India');
```

## Input

| Field | What it does |
|---|---|
| `listingTypes` | `sellOffers`, `buyOffers`, `suppliers`, `buyers` (default `sellOffers`) |
| `searchTerms` | Material keywords, one search each: `copper`, `aluminium ubc`, `hms 1&2`, `pet bottles`, `occ` |
| `countries` | Country names as RecycleInMe writes them, e.g. `India`, `United Arab Emirates` |
| `startUrls` | Any recycleinme.com list page with its own filters |
| `maxResultsPerSearch` | Rows per keyword / country / URL; default 20, `0` = all |
| `uniqueCompanies` | First offer per company only (lead lists) |
| `withEmailOnly`, `withPhoneOnly`, `withWebsiteOnly` | Drop rows without that contact |
| `verifiedOnly`, `hotOffersOnly`, `companyTypes` | Narrow to verified companies, hot offers, or company types |

## Example script

`example.py` runs the actor (or reads a saved dataset), writes `recycleinme_leads.csv`, and prints offers by country and material, the biggest lots in metric tons, verified companies, and, when you scrape both sides, the countries that have sellers **and** buyers of the same material.

```bash
python example.py --token <YOUR_APIFY_TOKEN> --terms copper aluminium --types sellOffers buyOffers
python example.py --from-json sample.json      # offline, on the bundled sample
```

Real output on `sample.json` (20 copper sell offers from a 1 Nov 2026 run):

```
Offers by loading/delivery country:
  India                    4
  Canada                   4
  Indonesia                4
  United Kingdom           3
  ...
Materials:
  Copper                   10
  Electronic Scrap         6
  Scrap Metal              3
  Aluminium                1

Biggest lots (MT):
     5,000  Copper             Peru             IMPEX TECHNOLOGY
     5,000  Copper             Tanzania         UOIGOLDDIAMONDAFRICA SARL
     1,100  Electronic Scrap   United Kingdom   SIMPLE PLAS LTD
     1,100  Scrap Metal        United Kingdom   SIMPLE PLAS LTD
     1,000  Scrap Metal        Georgia          LLC GT GEORGIA 2016

RecycleInMe-verified companies: 3 of 20
  NAWAB IRON & STEEL RE-ROLLING MILLS    Mills      India
  ELIOT GREEN SOLUTIONS PVT LTD          Trading    India
  AI Wasib FZCO                          Trading    Israel
```

## Output row (trimmed, real)

```json
{
  "recordType": "sellOffer",
  "offerTitle": "Supplying 10 MT Used Railway Copper Contact Wire Scrap from Kota to Global Markets",
  "subcategory": "Copper",
  "quantity": "10 MT",
  "packing": "On Request",
  "offerCity": "Kota",
  "offerCountry": "India",
  "postedMonth": "Oct 2026",
  "companyName": "NAWAB IRON & STEEL RE-ROLLING MILLS",
  "companyType": "Mills",
  "yearEstablished": 2009,
  "email": "[redacted]@gmail.com",
  "membership": "Ultimate",
  "rimVerified": true
}
```

In this sample, e-mail and phone are redacted and offer descriptions and usernames are left out. The actor itself returns the company contacts as published, and never the contact person's name. Directory rows (`suppliers`, `buyers`) also carry street address, website, mobile and traded materials.

## Price and limits

- **$1.50 per 1,000 rows**, contacts included, no start fee (live Store price, 21 Nov 2026). Filtered rows, duplicates and failed requests are not charged.
- 10 rows per RecycleInMe page; about 4 s for 20 rows.
- Prices are rare on the site: scrap sellers quote on request.
- Contacts are business contacts that companies publish; GDPR / CAN-SPAM still apply to how you use them.

## License

MIT for the code in this repo. The actor itself is a paid Apify tool.

Need a custom scraper or a ready dataset? Hire me on Fiverr: https://www.fiverr.com/rel8ble
