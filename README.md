# BABA Highway Lighting

Highway lighting products with documented Buy America (BABA) evidence, checked weekly against state DOT approved
product lists.

**Website:** https://babaqpl.github.io/highway-lighting/

Manufactured products are checked against 23 CFR 635.410(c)(1)(vii)(B), which applies to projects obligated on or
after Oct 1, 2026:

1. Manufactured (final assembly) in the United States
2. Domestic components over 55% of total component cost

This is an independent research aid, not a certification, and is not affiliated with FHWA or any state DOT. Get the
manufacturer's project-specific certification and confirm acceptance with the DOT.

Corrections: please open an issue.

Open `index.html` for the start page (one card per list). `compliance.html` holds the rule references, the compliant
families and the state DOT lists reviewed; weekly snapshots of it are in `archive/`.
`states.html` is the state-by-state overview: whether each DOT's approved or qualified products list prints a Buy America
indicator, what it is called, which rule it refers to and which products carry it.

Fixture pages list DOT-certified fixtures with downloadable `.ies` files and manufacturer cut sheets:
`fixtures-480v.html` and `fixtures-120-277v.html` are the full lists by voltage, `fixtures-3k.html` and `fixtures-4k.html`
are 480V color-temperature filters, and `fixtures.html` links to the voltage pages. Each table has a three-position slider
(fixture details, cut sheet and order notes, BABA nuances), sortable columns and two-line rows sized to the screen.

**Strict design (default).** `fixtures-480v.html` and `fixtures-120-277v.html` are the full lists: every configuration a
state DOT prints as Phase 2 at that voltage, at any color temperature (there is no 3000K requirement). `fixtures.html` links to
both. `fixtures-3k.html` and `fixtures-4k.html` are 480V filters. Listings
with a placeholder voltage code are not shown. `data/site.json` has `"show_unlisted": false`: every page shows only rows that a state DOT list
prints, with that exact model number, as Buy America compliant for projects obligated on or after Oct 1, 2026. Setting it to
`true` and re-running the build scripts restores the earlier design, which also showed TxDOT rows with the
3000K option swapped in, the Current Lighting / Cree Lighting 480V 3000K section, and the index verification queue. That data
and the `.ies` files in `ies/current/` and `ies/cree/` stay in the repo; only the rendering changes.

Fixture pages show **Phase 2 listings only** (a state DOT states US final assembly and more than 55% domestic component
cost, for projects obligated on or after Oct 1, 2026). Rows a DOT flags only for Phase 1, as "eligible"/"BAA" with no phase,
or for project-level certification were removed on 2026-11-09 and are kept, unrendered, in `data/fixtures_removed.json`.

`fixtures-3k.html` also has a **Current Lighting and Cree Lighting** section (`focus` in `data/fixtures.json`): 480V 3000K
roadway (about 20,000 lm, Type II/III) and high mast (about 250–500W) configurations with `.ies` files in `ies/current/` and
`ies/cree/`, each with what the state DOT lists actually say. None of those exact configurations has a DOT Phase 2 statement. Gen 7 ERL2 rows carry Current's
"D1 = BABA Compliant" ordering suffix (manufacturer option, no DOT listing).

Fixture page first source: TxDOT's Roadway Illumination MPL, "Compliant v5" entries (projects obligated on/after Oct 1, 2026).

## How it works

| File | Purpose |
| --- | --- |
| `data/sources.json` | One entry per state DOT approved/qualified product list: URL, what the list prints about Buy America (`flag_type`, `flag_name`, `flag_rule`, `phase2_explicit`), the products that carry the flag, and how compliance is certified otherwise. |
| `data/luminaires.json` | Luminaire entries with DOT listing(s) and evidence. Edited by hand. |
| `data/rule.json` | Summary of the federal rule shown at the top of the page. |
| `data/source_status.json` | Written by the weekly check: content hash and changed/unchanged per list. |
| `scripts/build_site.py` | Builds `index.html` (start page, also written to `fixtures.html`), `compliance.html` and `archive/YYYY-MM-DD.html`. |
| `data/fixtures.json` | Fixture configurations (catalog number, DOT listing, cut sheet, .ies) and the page filter. |
| `ies/<manufacturer>/` | Copies of manufacturer .ies files; each entry links to its source. |
| `cutsheets/<manufacturer>/` | Copies of cut sheets whose official site blocks automated downloads. |
| `scripts/build_fixtures.py` | Builds the fixture pages from `data/fixtures.json` and `data/site.json`. |
| `data/leads.json` / `scripts/build_leads.py` | `leads.html`: Buy America clues that are not a state DOT Phase 2 statement for an exact model number (kept apart from the fixture pages). |
| `scripts/build_states.py` | Builds `states.html`, the state-by-state overview of what each DOT list prints about Buy America, from `data/sources.json`. |
| `scripts/check_sources.py` | Downloads each DOT list and flags lists that changed since last week. |
| `.github/workflows/weekly-update.yml` | Runs the check and the build scripts every Monday, commits the pages, and opens an issue listing changed DOT lists. |

An entry appears in the **Compliant luminaires** table only when `final_assembly_us` and `domestic_content_55` are
both `"stated"`. Everything else is shown in the **Verification queue**.

## Weekly routine

1. The workflow runs Monday and opens a "Weekly review" issue if any DOT list changed.
2. Review those lists, then add, update, or remove entries in `data/luminaires.json`.
3. Run `python3 scripts/build_site.py` (or re-run the workflow) and commit.

## Adding a luminaire

```json
{
  "id": "ks-acme-roadway-x",
  "manufacturer": "Acme Lighting",
  "model": "Roadway X (order with BABA option)",
  "product_type": "LED roadway luminaire",
  "states": [{"state": "KS", "list_name": "PQL-24.2", "listing_id": "LED-A", "dot_list_url": "https://..."}],
  "final_assembly_us": "stated",
  "domestic_content_55": "stated",
  "evidence_level": "manufacturer-declared",
  "evidence": [{"summary": "Manufacturer BABA certificate", "url": "https://..."}],
  "notes": "",
  "last_verified": "2026-11-06"
}
```

`evidence_level` is `dot-flagged` when the DOT list itself marks the product compliant, otherwise `manufacturer-declared`.

This index is a research aid, not a certification. Always get the manufacturer's project-specific Buy America
certification and confirm acceptance with the DOT.
