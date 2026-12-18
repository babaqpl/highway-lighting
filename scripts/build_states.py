#!/usr/bin/env python3
"""Build states.html: what each state DOT product list prints about Buy America.

Reads data/sources.json (one entry per state DOT). The page answers, state by state: does the approved or
qualified products list print a Buy America indicator, what is it called, which rule does it refer to, which
products carry it, and how is compliance certified when the list says nothing.

A flag is reported only when the DOT prints it. "Phase 2" means the DOT's wording names projects obligated on or
after Oct 1, 2026 or the 55% domestic component test of 23 CFR 635.410(c)(1)(vii)(B).

Usage: python3 scripts/build_states.py [--date YYYY-MM-DD]
Standard library only.
"""

import argparse
import datetime as dt
import pathlib

from build_site import (CSS, FLAG, ROW_JS, STATE_NAMES, SV_CSS, SV_JS, e, flag_key, flag_meta, link, load, site_nav,
                        view_slider, view_table, vtd)

ROOT = pathlib.Path(__file__).resolve().parent.parent

SLIDER_LABELS = ["List & flag", "Products covered", "Certification & nuances"]
# (label, slider view): "" = always shown
HEADERS = [("State", ""), ("Product list", ""),
           ("Buy America flag", "1"), ("Flag as printed", "1"), ("Refers to", "1"), ("Edition", "1"),
           ("Products flagged", "2"), ("Luminaires", "2"),
           ("How compliance is certified", "3"), ("Nuances", "3")]

JS = """
const q=document.getElementById('q'),ff=document.getElementById('ff');
function apply(){const t=q.value.trim().toLowerCase(),f=ff.value;let n=0;
document.querySelectorAll('tbody tr[data-search]').forEach(r=>{const ok=(!t||r.dataset.search.includes(t))&&(!f||r.dataset.flag===f);r.hidden=!ok;if(ok)n++;});
document.getElementById('count').textContent=n;}
q.addEventListener('input',apply);ff.addEventListener('change',apply);
""" + ROW_JS


def list_links(s):
    lists = s.get("lists") or [{"name": s.get("list_name") or "Product list", "url": s.get("url")}]
    return " · ".join(link(x.get("url"), x.get("name") or "Product list") for x in lists if x.get("name") or x.get("url"))


def text(value):
    """Cell text for a free-text field; lists are joined, empty becomes a dash."""
    if isinstance(value, (list, tuple)):
        value = ", ".join(str(v) for v in value if v)
    return str(value).strip() if value else ""


def cell(value, view, cls=""):
    t = text(value)
    return vtd(e(t) if t else "—", view, cls, t or None)


def row(s):
    code = s.get("state", "")
    name = STATE_NAMES.get(code, code)
    key = flag_key(s)
    label, tone, _, meaning = flag_meta(key)
    lists = s.get("lists") or []
    edition = text(s.get("edition")) or " · ".join(x.get("edition", "") for x in lists if x.get("edition"))
    printed = text(s.get("flag_name"))
    legend = text(s.get("flag_legend"))
    flagged = text(s.get("categories_flagged"))
    counts = text(s.get("flag_counts"))
    nuances = text(s.get("nuances")) or text(s.get("baba_notes"))
    search = " ".join([code, name, s.get("agency", ""), label, printed, text(s.get("flag_rule")), flagged,
                       text(s.get("luminaires")),
                       " ".join(x.get("name", "") for x in lists), s.get("list_name", "")]).lower()
    printed_html = (f"<strong>{e(printed)}</strong>" + (f' <span class="muted">{e(legend)}</span>' if legend else "")) if printed else "—"
    flagged_html = (e(flagged) + (f' <span class="muted">{e(counts)}</span>' if counts else "")) if flagged else (e(counts) if counts else "—")
    return (
        f'<tr data-search="{e(search)}" data-flag="{e(key)}">'
        + vtd(f'<strong>{e(code)}</strong> <span class="muted">{e(name)}</span>', "", "", s.get("agency"))
        + vtd(list_links(s), "", "", " · ".join(x.get("name", "") for x in lists) or s.get("list_name"))
        + vtd(f'<span class="badge {tone}">{e(label)}</span>', "1", "c-b", meaning)
        + vtd(printed_html, "1", "", (printed + (": " + legend if legend else "")) or None)
        + cell(s.get("flag_rule"), "1")
        + cell(edition, "1")
        + vtd(flagged_html, "2", "", " ".join(x for x in (flagged, counts) if x) or None)
        + cell(s.get("luminaires") or s.get("luminaire_category"), "2", "muted")
        + cell(s.get("certification"), "3", "wide")
        + cell(nuances, "3", "wide muted")
        + "</tr>"
    )


def render(build_date):
    sources = load("sources.json", [])
    order = lambda s: (flag_meta(flag_key(s))[2], STATE_NAMES.get(s.get("state"), s.get("state", "")))
    rows = sorted(sources, key=order)
    counts = {}
    for s in rows:
        counts[flag_key(s)] = counts.get(flag_key(s), 0) + 1
    keys = ["phase2"] + list(FLAG)
    stats = "".join(f'<span><b>{counts.get(k, 0)}</b>{e(flag_meta(k)[0].lower())}</span>' for k in keys if counts.get(k))
    opts = "".join(f'<option value="{k}">{e(flag_meta(k)[0])} ({counts.get(k, 0)})</option>' for k in keys if counts.get(k))
    legend = "".join(f'<li><span class="badge {flag_meta(k)[1]}">{e(flag_meta(k)[0])}</span> {e(flag_meta(k)[3])}</li>' for k in keys)
    reviewed = max((s.get("reviewed") or s.get("last_reviewed") or "" for s in rows), default="")
    body = "\n".join(row(s) for s in rows)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>BABA State Lists</title>
<meta name="description" content="What each state DOT approved or qualified products list prints about FHWA Buy America: the flag, what it refers to, the products covered and how compliance is certified otherwise.">
<style>{CSS}{SV_CSS}</style>
</head>
<body class="view1">
<main>
<h1>BABA state product lists · what each DOT prints</h1>
<div class="muted">Buy America indicators on state DOT approved and qualified product lists · Lists reviewed {e(reviewed)} · Updated {e(build_date)}</div>
<div class="small">{site_nav("states.html")}</div>

<div class="stats">
  <span><b id="count">{len(rows)}</b>DOT lists</span>
  {stats}
</div>

<details class="card" style="padding:6px 14px">
<summary style="cursor:pointer"><strong>How to read this</strong> <span class="muted">(tap to open)</span></summary>
<p>A flag is reported only when the DOT prints it on its own list or in its own document. A product being on an approved list
does not by itself mean it meets Buy America; where the list prints nothing, compliance is certified for each project.</p>
<ul>{legend}</ul>
<div class="muted">"Refers to" names the rule the DOT's wording points at: FHWA manufactured products (23 CFR 635.410(c)), iron and steel
(23 CFR 635.410(b)), BABA construction materials (2 CFR 184), or the Buy American Act, which is a different law for federal purchasing.
Use the slider to switch columns. Rows are two lines each; tap a row to open it and a column header to sort.
Research aid, not a certification. Rule text: <a href="compliance.html#cfr">CFR references</a>. Lists that could not be read: <a href="leads.html#blocked">leads page</a>.</div>
</details>

<div class="controls">
  <input id="q" type="search" placeholder="Search state, flag, or product type" aria-label="Search">
  <select id="ff" aria-label="Filter by flag"><option value="">Flag</option>{opts}</select>
  {view_slider(SLIDER_LABELS)}
</div>

{view_table(HEADERS, body, "No state lists yet.")}

<footer>
Generated by <code>scripts/build_states.py</code> from <code>data/sources.json</code>. This page is a research aid, not a certification.
</footer>
</main>
<script>{JS}{SV_JS}</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    args = ap.parse_args()
    ROOT.joinpath("states.html").write_text(render(args.date), encoding="utf-8")
    print(f"Built states.html for {args.date}")


if __name__ == "__main__":
    main()
