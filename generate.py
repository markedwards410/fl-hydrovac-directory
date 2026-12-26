#!/usr/bin/env python3
"""Hydrovac Florida (hydrovacflorida.com) static site generator.

Standard library only. Reads data/listings.json and writes HTML pages, assets,
sitemap.xml and robots.txt into the repo root. CNAME is never touched.

  python3 -W error generate.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SITE_NAME = "Hydrovac Florida"
BASE_URL = "https://hydrovacflorida.com/"
CONTACT = "hello@hydrovacflorida.com"
CONTACT_LINK = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'
DBPR = "https://www.myfloridalicense.com/wl11.asp"
UPDATED = "December 25, 2026"
REPO = "https://github.com/markedwards410/fl-hydrovac-directory"
e = html.escape

COUNTIES = [
    ("alachua", "Alachua", "North Central"), ("baker", "Baker", "Northeast"), ("bay", "Bay", "Panhandle"),
    ("bradford", "Bradford", "Northeast"), ("brevard", "Brevard", "Space Coast"), ("broward", "Broward", "South Florida"),
    ("calhoun", "Calhoun", "Panhandle"), ("charlotte", "Charlotte", "Southwest"), ("citrus", "Citrus", "Nature Coast"),
    ("clay", "Clay", "Northeast"), ("collier", "Collier", "Southwest"), ("columbia", "Columbia", "North Central"),
    ("desoto", "DeSoto", "Southwest"), ("dixie", "Dixie", "Nature Coast"), ("duval", "Duval", "Northeast"),
    ("escambia", "Escambia", "Panhandle"), ("flagler", "Flagler", "Northeast"), ("franklin", "Franklin", "Panhandle"),
    ("gadsden", "Gadsden", "Panhandle"), ("gilchrist", "Gilchrist", "North Central"), ("glades", "Glades", "Southwest"),
    ("gulf", "Gulf", "Panhandle"), ("hamilton", "Hamilton", "North Central"), ("hardee", "Hardee", "Central"),
    ("hendry", "Hendry", "Southwest"), ("hernando", "Hernando", "Tampa Bay"), ("highlands", "Highlands", "Central"),
    ("hillsborough", "Hillsborough", "Tampa Bay"), ("holmes", "Holmes", "Panhandle"), ("indian-river", "Indian River", "Treasure Coast"),
    ("jackson", "Jackson", "Panhandle"), ("jefferson", "Jefferson", "Panhandle"), ("lafayette", "Lafayette", "North Central"),
    ("lake", "Lake", "Central"), ("lee", "Lee", "Southwest"), ("leon", "Leon", "Panhandle"),
    ("levy", "Levy", "Nature Coast"), ("liberty", "Liberty", "Panhandle"), ("madison", "Madison", "North Central"),
    ("manatee", "Manatee", "Tampa Bay"), ("marion", "Marion", "North Central"), ("martin", "Martin", "Treasure Coast"),
    ("miami-dade", "Miami-Dade", "South Florida"), ("monroe", "Monroe", "Florida Keys"), ("nassau", "Nassau", "Northeast"),
    ("okaloosa", "Okaloosa", "Panhandle"), ("okeechobee", "Okeechobee", "Central"), ("orange", "Orange", "Central"),
    ("osceola", "Osceola", "Central"), ("palm-beach", "Palm Beach", "South Florida"), ("pasco", "Pasco", "Tampa Bay"),
    ("pinellas", "Pinellas", "Tampa Bay"), ("polk", "Polk", "Central"), ("putnam", "Putnam", "Northeast"),
    ("santa-rosa", "Santa Rosa", "Panhandle"), ("sarasota", "Sarasota", "Southwest"), ("seminole", "Seminole", "Central"),
    ("st-johns", "St. Johns", "Northeast"), ("st-lucie", "St. Lucie", "Treasure Coast"), ("sumter", "Sumter", "Central"),
    ("suwannee", "Suwannee", "North Central"), ("taylor", "Taylor", "North Central"), ("union", "Union", "Northeast"),
    ("volusia", "Volusia", "Central"), ("wakulla", "Wakulla", "Panhandle"), ("walton", "Walton", "Panhandle"),
    ("washington", "Washington", "Panhandle"),
]
COUNTY_NAMES = {s: n for s, n, _ in COUNTIES}

GUIDES = [
    ("sunshine-811", "Sunshine 811 (Call Before You Dig) & Fla. Stat. Chapter 556"),
    ("public-vs-private-locating", "Public 811 Marks vs. Private Utility Locating"),
    ("dbpr-cuc-license", "Florida Underground Utility Licensing: DBPR CUC vs. RU"),
    ("hydrovac-vs-mechanical", "Hydro Excavation vs. Mechanical Digging in Florida's Sandy Soil"),
]


def load_listings():
    with open(DATA / "listings.json", encoding="utf-8") as f:
        return json.load(f)["listings"]


def by_county(listings):
    out = {s: [] for s, _, _ in COUNTIES}
    for item in listings:
        for slug in [item["county"]] + item.get("also", []):
            out.setdefault(slug, []).append(item)
    return out


LOGO = ('<svg class="logo" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="9" fill="#102336"/>'
        '<path d="M6 27h17l3-9h6v9h2" fill="none" stroke="#e2e8f0" stroke-width="2.2" stroke-linejoin="round"/>'
        '<circle cx="12" cy="30" r="2.6" fill="#f59e0b"/><circle cx="27" cy="30" r="2.6" fill="#f59e0b"/>'
        '<path d="M9 22c0-5 4-8 9-8" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M31 8v9" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round"/><path d="M28.5 14.5 31 18l2.5-3.5" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')

NAV = [("", "Home"), ("#hydrovac-estimator", "Cost Estimator"), ("#quote-request", "Request Quotes"),
       ("guides/", "Florida 811 & CUC Guides"), ("counties/", "Directory")]


LD_SITE_DESCRIPTION = "Statewide Florida hydro excavation (hydrovac) directory with a hydrovac cost and truck-hour estimator, Sunshine 811 and DBPR CUC licensing guides, and hydrovac, vacuum truck, and vacuum excavation companies listed for all 67 Florida counties."
LD_ORG_DESCRIPTION = "Independent informational B2B directory of Florida hydro excavation, hydrovac, vacuum truck, and subsurface utility locating companies, with planning tools and guides. Not affiliated with or endorsed by Sunshine 811, the Florida Department of Transportation (FDOT), or the Florida Department of Business and Professional Regulation (DBPR)."
LD_SECTIONS = [
    ("Hydrovac Cost & Truck-Hour Estimator", "#hydrovac-estimator"),
    ("Request Free Local Quotes", "#quote-request"),
    ("Florida 811, Utility Locating & CUC Licensing Guides", "guides/"),
    ("Hydro Excavation & Hydrovac Companies by County", "counties/"),
    ("Hydrovac Companies: List Your Business Free", "#list-your-business"),
]
LD_COUNTY_TITLE = "{name} County Hydro Excavation & Hydrovac Companies"
LD_COUNTY_DESC = "Hydro excavation, hydrovac, and vacuum truck companies serving {name} County, Florida, with a link to verify Florida DBPR contractor licenses."
LD_COUNTY_LIST = "Hydro excavation and hydrovac companies listed for {name} County"
LD_HUB_TITLE = "Hydro Excavation & Hydrovac Companies by County"
LD_GUIDES_TITLE = "Florida Hydro Excavation Guides: Sunshine 811, Utility Locating & CUC Licensing"
LD_GUIDES_CRUMB = "Florida 811 & CUC Guides"
LD_LLMS_SUMMARY = "Statewide Florida hydro excavation (hydrovac) tools and an independent B2B directory of hydrovac, vacuum truck, vacuum excavation, and subsurface utility locating companies, with {listings} listings shown across {covered} of the 67 Florida counties."
LD_LLMS_NOTE = "Hydrovac Florida is an independent informational directory and is not affiliated with or endorsed by Sunshine 811, the Florida Department of Transportation (FDOT), or the Florida Department of Business and Professional Regulation (DBPR). Listings describe what each company publicly states on its own website. Always verify a contractor's license on the official Florida DBPR license search (https://www.myfloridalicense.com/wl11.asp). Cost estimates are illustrative planning estimates, not quotes. Guides are general information, not legal or engineering advice; confirm requirements with Sunshine 811 and the authority having jurisdiction."
LD_LLMS_TOOLS = [
    ("Homepage", "", "overview of the estimator, quote request form, guides, and county directory", None),
    ("Hydrovac Cost & Truck-Hour Estimator", "#hydrovac-estimator", "illustrative 2026 Florida B2B planning range by job type, truck hours, and disposal/mobilization", None),
    ("Request Free Local Quotes", "#quote-request", "browser-only form that opens a pre-filled email to hello@hydrovacflorida.com", None),
    ("Florida Hydro Excavation Guides", "guides/", "Sunshine 811 and Chapter 556, public vs. private locating, DBPR CUC vs. RU licensing, and hydrovac vs. mechanical digging", None),
    ("Hydro Excavation & Hydrovac Companies by County", "counties/", "all 67 Florida county pages", None),
    ("Florida DBPR Contractor License Search", None, "official state license lookup", "https://www.myfloridalicense.com/wl11.asp"),
    ("List Your Business Free", "#list-your-business", "for hydrovac and vacuum truck companies that want to be listed", None),
]


# ---------------------------------------------------------------------------
# Schema.org JSON-LD structured data + llms.txt (for Google and AI search)
# ---------------------------------------------------------------------------
def jsonld_script(data):
    """Serialize JSON-LD safely for embedding in HTML (</ becomes backslash-slash)."""
    payload = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return '<script type="application/ld+json">\n' + payload + "\n</script>"


def _breadcrumb(items, crumb_id):
    return {
        "@type": "BreadcrumbList",
        "@id": crumb_id,
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": item}
            for i, (name, item) in enumerate(items)
        ],
    }


def _listing_item(position, entry):
    item = {"@type": "LocalBusiness", "name": entry["name"]}
    if entry.get("url"):
        item["url"] = entry["url"]
    if entry.get("city"):
        item["address"] = {"@type": "PostalAddress", "addressLocality": entry["city"], "addressRegion": "FL", "addressCountry": "US"}
    if entry.get("phone"):
        item["telephone"] = entry["phone"]
    if entry.get("services"):
        item["description"] = "Services listed: " + ", ".join(entry["services"])
    return {"@type": "ListItem", "position": position, "item": item}


def _home_jsonld():
    org_id = BASE_URL + "#organization"
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": BASE_URL + "#website",
                "url": BASE_URL,
                "name": SITE_NAME,
                "description": LD_SITE_DESCRIPTION,
                "inLanguage": "en-US",
                "publisher": {"@id": org_id},
            },
            {
                "@type": "Organization",
                "@id": org_id,
                "name": SITE_NAME,
                "url": BASE_URL,
                "email": CONTACT,
                "description": LD_ORG_DESCRIPTION,
                "areaServed": {"@type": "State", "name": "Florida"},
                "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": CONTACT},
            },
            {
                "@type": "ItemList",
                "@id": BASE_URL + "#sections",
                "name": "Key sections and tools on " + SITE_NAME,
                "numberOfItems": len(LD_SECTIONS),
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": name, "url": BASE_URL + p}
                    for i, (name, p) in enumerate(LD_SECTIONS)
                ],
            },
        ],
    }


def _county_jsonld(slug, items):
    name = COUNTY_NAMES[slug]
    page_url = BASE_URL + "counties/" + slug + "/"
    graph = [
        {
            "@type": "CollectionPage",
            "@id": page_url + "#webpage",
            "url": page_url,
            "name": LD_COUNTY_TITLE.format(name=name),
            "description": LD_COUNTY_DESC.format(name=name),
            "inLanguage": "en-US",
            "isPartOf": {"@id": BASE_URL + "#website"},
            "about": {"@type": "AdministrativeArea", "name": f"{name} County, Florida"},
            "breadcrumb": {"@id": page_url + "#breadcrumb"},
        },
        _breadcrumb([
            (SITE_NAME, BASE_URL),
            ("Counties", BASE_URL + "counties/"),
            (f"{name} County", page_url),
        ], page_url + "#breadcrumb"),
    ]
    if items:
        graph[0]["mainEntity"] = {"@id": page_url + "#listings"}
        graph.append({
            "@type": "ItemList",
            "@id": page_url + "#listings",
            "name": LD_COUNTY_LIST.format(name=name),
            "numberOfItems": len(items),
            "itemListElement": [_listing_item(i + 1, x) for i, x in enumerate(items)],
        })
    return {"@context": "https://schema.org", "@graph": graph}


LD_SUBPAGES = {
    "counties/": (LD_HUB_TITLE, "Counties"),
    "guides/": (LD_GUIDES_TITLE, LD_GUIDES_CRUMB),
    "privacy/": ("Privacy Policy", "Privacy Policy"),
    "terms/": ("Terms of Use & Disclaimer", "Terms & Disclaimer"),
    "disclosure/": ("Sponsorship & Listing Disclosure", "Sponsorship & Listing Disclosure"),
}


def _subpage_jsonld(path, description):
    title, crumb = LD_SUBPAGES[path]
    page_url = BASE_URL + path
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": page_url + "#webpage",
                "url": page_url,
                "name": title,
                "description": description,
                "inLanguage": "en-US",
                "isPartOf": {"@id": BASE_URL + "#website"},
                "breadcrumb": {"@id": page_url + "#breadcrumb"},
            },
            _breadcrumb([(SITE_NAME, BASE_URL), (crumb, page_url)], page_url + "#breadcrumb"),
        ],
    }


def _meta_description(content):
    m = re.search(r'<meta name="description" content="([^"]*)"', content)
    return html.unescape(m.group(1)) if m else ""


_LD_GROUPS = {}


def add_jsonld(path, content):
    """Inject the right JSON-LD block into <head> of a generated page."""
    data = None
    if path == "index.html":
        data = _home_jsonld()
    elif path.startswith("counties/") and path.endswith("/index.html") and path != "counties/index.html":
        slug = path.split("/")[1]
        if slug in COUNTY_NAMES:
            data = _county_jsonld(slug, _LD_GROUPS.get(slug, []))
    elif path.endswith("/index.html") and path[: -len("index.html")] in LD_SUBPAGES:
        data = _subpage_jsonld(path[: -len("index.html")], _meta_description(content))
    if data is None or "application/ld+json" in content:
        return content
    return content.replace("</head>", jsonld_script(data) + "\n</head>", 1)


def build_llms_txt(listings, groups):
    rows = sorted(((len(groups.get(s, [])), n, s) for s, n, _ in COUNTIES), key=lambda r: (-r[0], r[1]))
    covered = sum(1 for r in rows if r[0])
    top = "\n".join(f"- [{n} County]({BASE_URL}counties/{s}/): {k} listing{'s' if k != 1 else ''}" for k, n, s in rows[:12] if k)
    all_counties = ", ".join(f"[{n}]({BASE_URL}counties/{s}/)" for _, n, s in sorted(rows, key=lambda r: r[1]))
    guides = "\n".join(f"- [{t}]({BASE_URL}guides/#{g})" for g, t in GUIDES)
    tools = "\n".join((f"- [{name}]({BASE_URL}{p})" if p is not None else f"- [{name}]({ext})") + (f": {desc}" if desc else "") for name, p, desc, ext in LD_LLMS_TOOLS)
    return f"""# {SITE_NAME}

> {LD_LLMS_SUMMARY.format(listings=len(listings), covered=covered)}

{LD_LLMS_NOTE}

## Key pages and tools

{tools}

## Guides

{guides}

## Counties with the most listings

{top}

## All 67 county pages

{all_counties}

## Legal

- [Privacy Policy]({BASE_URL}privacy/)
- [Terms of Use & Disclaimer]({BASE_URL}terms/)
- [Sponsorship & Listing Disclosure]({BASE_URL}disclosure/)

## Contact

- Email: {CONTACT}
- Sitemap: {BASE_URL}sitemap.xml
"""


def layout(path, title, description, body):
    links = []
    for p, label in NAV:
        if p.startswith("#"):
            href = ("/" + p) if path == "" else ("/" + p)
        else:
            href = "/" + p
        current = ' aria-current="page"' if p == path else ""
        links.append(f'<a href="{href}"{current}>{e(label)}</a>')
    nav = "\n".join(links)
    full_title = title if path == "" else f"{title} | {SITE_NAME}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(BASE_URL + path)}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#102336">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/">{LOGO}<span>{SITE_NAME}</span></a>
    <nav class="nav" aria-label="Main">{nav}</nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p class="footer-brand">{SITE_NAME}</p>
    <p class="footer-disclaimer">Hydrovac Florida is an independent informational directory and is <strong>not affiliated with or endorsed by</strong> Sunshine 811 (Sunshine State One Call of Florida, Inc.), the Florida Department of Transportation (FDOT), or the Florida Department of Business and Professional Regulation (DBPR). Listings describe what each company publicly states on its own website as of {UPDATED}. Always verify a contractor's license on the <a href="{DBPR}" target="_blank" rel="noopener noreferrer">official Florida DBPR license search</a>, and call Sunshine 811 before digging.</p>
    <p><a href="/counties/">All 67 counties</a> · <a href="/guides/">Florida 811 &amp; CUC guides</a> · <a href="/#hydrovac-estimator">Cost estimator</a> · <a href="/#quote-request">Request free quotes</a> · <a href="/#list-your-business">List your business free</a> · <a href="mailto:{CONTACT}">{CONTACT}</a></p>
    <p class="footer-credits"><strong>Photo credits:</strong> Vacuum truck test pitting by MTA Capital Construction Mega Projects, <a href="https://creativecommons.org/licenses/by/2.0/" target="_blank" rel="noopener noreferrer">CC BY 2.0</a>, via Wikimedia Commons (cropped and converted to WebP) · Road works on Universal Boulevard, Orlando by Beno&icirc;t Prieur, <a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener noreferrer">CC0</a>, via Wikimedia Commons (converted to WebP) · Dolphin-Palmetto interchange construction, Miami-Dade by B137, <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener noreferrer">CC BY-SA 4.0</a>, via Wikimedia Commons (converted to WebP; adapted versions remain under CC BY-SA 4.0).</p>
    <p class="footer-legal"><a href="/privacy/">Privacy Policy</a> · <a href="/terms/">Terms &amp; Disclaimer</a> · <a href="/disclosure/">Sponsorship &amp; Listing Disclosure</a> · <a href="{REPO}" rel="noopener">Source on GitHub</a></p>
  </div>
</footer>
<script src="/assets/app.js" defer></script>
</body>
</html>
"""


def hero(kicker, title, lead):
    return f"""<section class="page-hero"><div class="wrap">
<p class="kicker">{e(kicker)}</p>
<h1>{e(title)}</h1>
<p class="lead">{lead}</p>
</div></section>"""


def dbpr_note(county_name):
    return f"""<aside class="note note-license" role="note"><strong>Check licensing before you hire.</strong> Underground utility installation and repair work in Florida is commonly performed by contractors holding a Florida underground utility and excavation license, such as a Certified Underground Utility &amp; Excavation Contractor (<strong>CUC</strong>) or a Registered (<strong>RU</strong>) license, while locating and SUE work may be done by specialized locating firms. Look up any contractor for free on the official Florida DBPR license search: <a href="{DBPR}" target="_blank" rel="noopener noreferrer">myfloridalicense.com license verification</a>. Where a listing shows a license number, it is the number the company displays on its own website. A listing on this {e(county_name)} County page is not a license check or an endorsement. Always call <a href="https://sunshine811.com/" target="_blank" rel="noopener noreferrer">Sunshine 811</a> before digging.</aside>"""


def listing_card(item, page_slug):
    home = item["county"]
    serves = ""
    if home != page_slug:
        serves = f'<span class="badge badge-muted">Based in {e(COUNTY_NAMES.get(home, home))} County</span>'
    chips = "".join(f"<li>{e(s)}</li>" for s in item.get("services", []))
    city = item["city"]
    if "not stated" in city or "serves Florida" in city or "multiple offices" in city:
        meta = [f'<span>{e(city)}</span>']
    else:
        meta = [f'<span>{e(city)}, FL</span>']
    if item.get("phone"):
        tel = "".join(ch for ch in item["phone"] if ch.isdigit())
        meta.append(f'<a href="tel:{tel}">{e(item["phone"])}</a>')
    lic = item.get("license", "")
    if lic:
        meta.append(f"<span>License shown on its site: {e(lic)}</span>")
    search = e(" ".join([item["name"], item["city"], " ".join(item.get("services", [])), item.get("summary", "")]).lower())
    return f"""<article class="card listing" data-search="{search}">
  <div class="card-top"><span class="badge">{e(COUNTY_NAMES.get(home, home))} County</span>{serves}</div>
  <h3>{e(item["name"])}</h3>
  <p class="meta">{" · ".join(meta)}</p>
  <p>{e(item["summary"])}</p>
  <ul class="chips">{chips}</ul>
  <div class="card-actions">
    <a class="btn btn-primary btn-sm" href="{e(item["url"])}" target="_blank" rel="noopener noreferrer">Visit website</a>
    <a class="btn btn-outline btn-sm" href="{DBPR}" target="_blank" rel="noopener noreferrer">Verify FL license</a>
  </div>
</article>"""


def county_options():
    return "\n".join(f'<option value="/counties/{s}/">{e(n)} County</option>' for s, n, _ in sorted(COUNTIES, key=lambda c: c[1]))


def county_grid(groups):
    cards = []
    for s, n, region in sorted(COUNTIES, key=lambda c: c[1]):
        k = len(groups.get(s, []))
        label = f"{k} listing{'s' if k != 1 else ''}" if k else "List your business free"
        cards.append(f'<a class="county-card{" has" if k else ""}" href="/counties/{s}/" data-county="{e(n.lower())}"><span class="county-name">{e(n)}</span><span class="county-count">{label}</span></a>')
    return "\n".join(cards)


ESTIMATOR = """
<section class="section" id="hydrovac-estimator"><div class="wrap">
  <div class="tool">
    <div class="tool-head"><p class="kicker">Free B2B planning tool</p><h2>Hydrovac Cost &amp; Truck-Hour Estimator</h2>
    <p>Pick the job type and estimated truck hours, and choose whether to include dump/disposal and travel mobilization, to see an illustrative 2026 Florida B2B planning range.</p></div>
    <form class="tool-grid" id="est-form" novalidate>
      <div class="fields">
        <label>Job type<select id="est-job">
          <option value="pothole" selected>Utility potholing / daylighting</option>
          <option value="slot">Slot trenching / narrow dig</option>
          <option value="cleanout">Storm drain / lift station / culvert vac-truck cleanout</option>
          <option value="emergency">Emergency utility expose / 24-7 dispatch</option>
        </select></label>
        <label for="est-hours">Estimated truck hours: <output id="est-hours-out" for="est-hours">4</output> hrs</label>
        <input type="range" id="est-hours" min="2" max="12" step="1" value="4" aria-describedby="est-hours-help">
        <p class="small muted" id="est-hours-help" style="margin:0">On-site truck time from 2 to 12 hours. Multi-day projects can be estimated one day at a time.</p>
        <label class="check"><input type="checkbox" id="est-disposal" checked> Include dump/disposal fees and travel mobilization</label>
        <button type="submit" class="btn btn-primary">Estimate planning range</button>
      </div>
      <div class="result" id="est-result" aria-live="polite"></div>
    </form>
    <p class="small muted">Illustrative planning estimates only, not quotes. Hydrovac pricing varies with soil and groundwater, depth, number of holes, debris volume, disposal site distance, traffic control, night or weekend work, and local rates. Get written quotes from local hydrovac companies and check any required license on the <a href="https://www.myfloridalicense.com/wl11.asp" target="_blank" rel="noopener noreferrer">DBPR license search</a>.</p>
  </div>
</div></section>"""

PHOTO_STRIP = """
<section class="section photo-strip" id="florida-corridors"><div class="wrap">
  <p class="kicker">Florida infrastructure corridors</p>
  <h2>Where Florida crews use hydro excavation</h2>
  <div class="photo-grid">
    <figure class="photo-card">
      <img src="/assets/img/orlando-road-works.webp" width="1200" height="900" loading="lazy" decoding="async" alt="Road construction crew working on Universal Boulevard in Orlando, Florida">
      <figcaption><strong>Central Florida &amp; the I-4 corridor.</strong> Road widening, utility relocation, and warehouse construction keep crews working around buried fiber, gas, water, and power lines. <span class="credit">Photo: Beno&icirc;t Prieur, <a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener noreferrer">CC0</a>, via Wikimedia Commons.</span></figcaption>
    </figure>
    <figure class="photo-card">
      <img src="/assets/img/miami-dolphin-palmetto-interchange.webp" width="1200" height="795" loading="lazy" decoding="async" alt="Highway interchange construction at the Dolphin-Palmetto interchange in Miami-Dade County, Florida">
      <figcaption><strong>South Florida interchanges.</strong> Dense underground utility networks and tight urban access make non-destructive daylighting and potholing common before excavation. <span class="credit">Photo: B137, <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener noreferrer">CC BY-SA 4.0</a>, via Wikimedia Commons.</span></figcaption>
    </figure>
  </div>
</div></section>"""


def sister_card():
    return """<section class="section section-sister"><div class="wrap">
  <aside class="sister" aria-label="Before you dig reminder">
    <div><p class="kicker">Before any excavation in Florida</p>
    <p class="sister-text">Notify Sunshine 811 at least 2 full business days before digging. Read our <a href="/guides/#sunshine-811">Sunshine 811 &amp; Chapter 556 guide</a>.</p></div>
    <a class="btn btn-outline btn-sm" href="https://sunshine811.com/" target="_blank" rel="noopener noreferrer">Visit Sunshine 811</a>
  </aside>
</div></section>"""


# ---- Request Free Local Quotes form (runs in the browser; opens a pre-filled mailto: email to {CONTACT}) ----
QUOTE_SERVICES = [
    'Utility potholing / daylighting',
    'Slot trenching / soft digging',
    'Storm drain / lift station / vac truck cleanout',
    'Subsurface utility locating (SUE)',
    'Emergency 24/7 hydrovac dispatch',
]
QUOTE_DETAILS_PLACEHOLDER = 'e.g. job site city, depth and access, number of holes or trench length, and timeline'
QUOTE_SHORT = 'Hydrovac'


def quote_county_options(selected=None):
    opts = ['<option value="">Choose the Florida county&hellip;</option>']
    for slug, n, _ in sorted(COUNTIES, key=lambda x: x[1]):
        sel = " selected" if slug == selected else ""
        opts.append(f'<option value="{e(n)} County"{sel}>{e(n)} County</option>')
    return "\n        ".join(opts)


def quote_form(slug=None, name=None, heading="h2"):
    """Quote request form. On a county page, pass slug/name to pre-select that county."""
    fid = f"quote-{slug}" if slug else "quote-home"
    services = "\n        ".join(f'<option value="{e(sv)}">{e(sv)}</option>' for sv in QUOTE_SERVICES)
    where = f" in {e(name)} County" if slug else " in your Florida county"
    return f"""<section class="section quote-section" id="quote-request"><div class="wrap">
  <div class="quote-card">
    <div class="quote-head"><p class="kicker">Free &middot; No obligation</p>
    <{heading}>Request Free Local Quotes</{heading}>
    <p>Tell us about your job site and we will share your request with local Florida hydro excavation and hydrovac companies serving{where}, so they can contact you with a quote.</p></div>
    <form class="quote-form" data-quote-to="{CONTACT}" data-quote-kind="{e(QUOTE_SHORT)}" action="mailto:{CONTACT}" method="get">
      <div class="two">
        <label for="{fid}-name">Name / company<input type="text" id="{fid}-name" name="name" required autocomplete="organization" maxlength="120"></label>
        <label for="{fid}-contact">Email or phone<input type="text" id="{fid}-contact" name="contact" required placeholder="you@company.com or (863) 555-0199" maxlength="160"></label>
      </div>
      <div class="two">
        <label for="{fid}-county">Florida County<select id="{fid}-county" name="county" required>
        {quote_county_options(slug)}
        </select></label>
        <label for="{fid}-service">Service needed<select id="{fid}-service" name="service" required>
        <option value="">Choose a service&hellip;</option>
        {services}
        </select></label>
      </div>
      <label for="{fid}-details">Job site details <span class="muted" style="font-weight:400">(city, depth/access, timeline)</span><textarea id="{fid}-details" name="details" rows="3" placeholder="{e(QUOTE_DETAILS_PLACEHOLDER)}" maxlength="2000"></textarea></label>
      <p class="small quote-consent">By submitting, you ask us to share your request with local Florida hydrovac companies serving your county so they can send you a quote. We never sell your information to data brokers. See our <a href="/privacy/">Privacy Policy</a>.</p>
      <button type="submit" class="btn btn-primary quote-submit">Open Pre-Filled Quote Email</button>
      <div class="quote-status" id="{fid}-status" role="status" aria-live="polite" hidden></div>
      <noscript><p class="small quote-noscript">This form needs JavaScript to build your email. You can also email your request directly to {CONTACT_LINK}.</p></noscript>
      <p class="small muted quote-fallback">Prefer to write it yourself? Send your request directly to {CONTACT_LINK}.</p>
    </form>
  </div>
</div></section>"""


def guide_cards():
    blurbs = {
        "sunshine-811": "When to notify Sunshine 811, how long a ticket stays valid, the tolerance zone, and why Florida law names vacuum excavation as a way to protect buried lines.",
        "public-vs-private-locating": "What member utilities mark after an 811 ticket, which privately owned lines are not marked, and when a private locator or SUE investigation helps.",
        "dbpr-cuc-license": "What a Florida underground utility and excavation contractor license covers, the difference between Certified (CUC) and Registered (RU), and how to verify a license.",
        "hydrovac-vs-mechanical": "How pressurized water and vacuum compare with buckets and augers in Florida's sandy soils and high water table, and where each method fits.",
    }
    return "\n".join(
        f'<a class="card guide-card" href="/guides/#{gid}"><h3>{e(t)}</h3><p>{e(blurbs[gid])}</p><span class="more">Read guide &rarr;</span></a>'
        for gid, t in GUIDES)


def list_cta():
    subject = f"mailto:{CONTACT}?subject=Free%20Listing%20Request"
    featured = f"mailto:{CONTACT}?subject=Exclusive%20Regional%20Sponsor%20Inquiry"
    return f"""<section class="section" id="list-your-business"><div class="wrap">
  <div class="callout">
    <div><h2>Hydrovac companies: list your business free</h2>
    <p>Basic listings are free for Florida hydro excavation, hydrovac, vacuum truck, vacuum excavation, and subsurface utility locating companies. Email your business name, website, city, county, counties served, and services. Exclusive regional sponsor placements may be offered later and will always be clearly labeled <strong>Sponsored</strong> or <strong>Paid Placement</strong>.</p></div>
    <div class="callout-actions"><a class="btn btn-sun" href="{subject}">Request a free listing</a><a class="btn btn-light" href="{featured}">Ask about exclusive regional sponsorship</a></div>
  </div>
</div></section>"""


HERO_PHOTO = """<figure class="hero-photo">
    <img src="/assets/img/vacuum-truck-test-pitting.webp" width="1200" height="900" decoding="async" fetchpriority="high" alt="Crew using a vacuum truck to excavate a test pit and expose buried utilities">
    <figcaption>Test pitting with a vacuum truck: pressurized water loosens the soil and the vacuum hose removes it, exposing buried lines without a bucket or blade. <span class="credit">Photo: MTA Capital Construction Mega Projects, <a href="https://creativecommons.org/licenses/by/2.0/" target="_blank" rel="noopener noreferrer">CC BY 2.0</a>, via Wikimedia Commons (cropped).</span></figcaption>
  </figure>"""


def build_index(listings, groups):
    total = len(listings)
    covered = sum(1 for s, _, _ in COUNTIES if groups.get(s))
    body = f"""<section class="hero"><div class="wrap hero-inner">
  <div class="hero-copy">
    <p class="kicker kicker-light">Florida's statewide hydro excavation &amp; hydrovac directory</p>
    <h1>Find Florida hydrovac &amp; vacuum truck companies, and plan your job before you dig.</h1>
    <p class="lead">A free hydrovac cost and truck-hour estimator, plain-English Sunshine 811, utility locating, and DBPR licensing guides, and a county-by-county directory of hydro excavation, vacuum truck, and subsurface utility locating companies across Florida.</p>
    <div class="quick-jumps">
      <a class="btn btn-sun" href="#hydrovac-estimator">Cost Estimator</a>
      <a class="btn btn-light" href="#quote-request">Request Free Quotes</a>
      <a class="btn btn-light" href="/guides/">Florida 811 &amp; CUC Guides</a>
      <a class="btn btn-light" href="#counties">Browse Counties</a>
      <a class="btn btn-light" href="{DBPR}" target="_blank" rel="noopener noreferrer">Verify a FL DBPR License</a>
    </div>
  </div>
  <div class="hero-side">
  {HERO_PHOTO}
  <form class="county-jump" id="county-jump">
    <label for="county-select"><strong>Jump to your county</strong></label>
    <select id="county-select" required>
      <option value="">Choose a Florida county&hellip;</option>
      {county_options()}
    </select>
    <button class="btn btn-primary" type="submit">Go</button>
    <p class="small">{total} verified companies shown across {covered} counties &middot; <a href="#counties">browse all 67</a></p>
  </form>
  </div>
</div></section>

{ESTIMATOR}
{PHOTO_STRIP}

<section class="section section-alt" id="guides"><div class="wrap">
  <p class="kicker">Florida 811, Utility Locating &amp; CUC Licensing Guides</p>
  <h2>Florida dig law, locating, and licensing, explained</h2>
  <div class="grid grid-4">{guide_cards()}</div>
  <p><a class="btn btn-outline" href="/guides/">See all Florida hydro excavation guides</a></p>
</div></section>

<section class="section" id="counties"><div class="wrap">
  <p class="kicker">B2B Directory</p>
  <h2>Hydro excavation &amp; hydrovac companies by county</h2>
  <p>Browse all 67 Florida counties, and check any contractor on the <a href="{DBPR}" target="_blank" rel="noopener noreferrer">official Florida DBPR license search</a> before hiring.</p>
  <label class="small" for="county-filter">Filter counties</label>
  <input type="search" id="county-filter" class="search" placeholder="Type a county name, e.g. Polk" autocomplete="off">
  <div class="county-grid" id="county-grid">
  {county_grid(groups)}
  </div>
  <p class="empty" id="county-empty" hidden>No county matches that name.</p>
</div></section>

{sister_card()}
{quote_form()}

{list_cta()}
"""
    return layout("", "Hydrovac Florida | Florida Hydro Excavation & Vacuum Truck Directory",
                  "Statewide Florida hydro excavation (hydrovac) directory with a hydrovac cost and truck-hour estimator, Sunshine 811 and DBPR CUC licensing guides, and hydrovac and vacuum truck companies listed by county.", body)


def build_counties_hub(groups):
    body = hero("B2B Directory", "Hydro Excavation & Hydrovac Companies by Florida County",
                "All 67 Florida counties have a page. Counties without listings yet show a free listing callout for local hydrovac and vacuum truck companies.")
    body += f"""<section class="section"><div class="wrap">
  <label class="small" for="county-filter">Filter counties</label>
  <input type="search" id="county-filter" class="search" placeholder="Type a county name" autocomplete="off">
  <div class="county-grid" id="county-grid">
  {county_grid(groups)}
  </div>
  <p class="empty" id="county-empty" hidden>No county matches that name.</p>
</div></section>
{sister_card()}
{list_cta()}"""
    return layout("counties/", "Hydro Excavation & Hydrovac Companies by County", "Browse hydro excavation, hydrovac, vacuum truck, and subsurface utility locating companies in all 67 Florida counties.", body)


def build_county_page(slug, name, region, items):
    n = len(items)
    body = hero(f"{name} County · {region} Florida", f"{name} County Hydro Excavation & Hydrovac Companies",
                e(f"Hydro excavation, hydrovac, vacuum truck, and subsurface utility locating companies serving {name} County, Florida."))
    if n:
        cards = "\n".join(listing_card(i, slug) for i in items)
        listing_block = f"""<label class="small" for="listing-filter">Search {e(name)} County listings</label>
  <input type="search" id="listing-filter" class="search" placeholder="Search by name, city, or service" autocomplete="off">
  <div class="grid grid-3 listings" id="listing-grid">
  {cards}
  </div>
  <p class="empty" id="listing-empty" hidden>No listings match. Try a different search.</p>"""
    else:
        subj = f"Free%20Listing%20Request%20-%20{name.replace(' ', '%20').replace('.', '')}%20County"
        listing_block = f"""<div class="callout callout-empty">
    <div><h3>List Your Business Free</h3><p>We don't have verified hydrovac or vacuum truck listings in {e(name)} County yet. If your company provides hydro excavation, vacuum truck, or utility locating services here, email {CONTACT_LINK} with your business name, website, city, and services to be added for free.</p></div>
    <a class="btn btn-sun" href="mailto:{CONTACT}?subject={subj}">List Your Business Free</a>
  </div>"""
    nearby = ""
    same = [(s, nm) for s, nm, r in COUNTIES if r == region and s != slug]
    if same:
        nearby = '<p class="nearby">Other counties in ' + e(region) + ' Florida: ' + " · ".join(
            f'<a href="/counties/{s}/">{e(nm)}</a>' for s, nm in sorted(same, key=lambda x: x[1])) + "</p>"
    body += f"""<section class="section"><div class="wrap">
  {dbpr_note(name)}
  <h2>{n} hydrovac &amp; vacuum truck listing{'s' if n != 1 else ''} serving {e(name)} County</h2>
  {listing_block}
  <p class="small muted">Listings summarize what each company states on its own website as of {UPDATED}. We do not verify licenses, insurance, or reviews. Check the DBPR license search above before hiring.</p>
  {nearby}
  <p><a href="/counties/">&larr; All 67 counties</a> · <a href="/#hydrovac-estimator">Hydrovac cost estimator</a> · <a href="/guides/#sunshine-811">Sunshine 811 guide</a> · <a href="/guides/">Florida 811 &amp; CUC guides</a></p>
</div></section>
{quote_form(slug, name, "h2")}
{sister_card()}
{list_cta()}"""
    return layout(f"counties/{slug}/", f"{name} County Hydro Excavation & Hydrovac Companies",
                  f"Hydro excavation, hydrovac, and vacuum truck companies serving {name} County, Florida, with a link to verify Florida DBPR contractor licenses.", body)


GUIDE_BODY = """
<article class="guide" id="sunshine-811">
<h2>Sunshine 811 (Call Before You Dig) &amp; Fla. Stat. Chapter 556</h2>
<p>Florida's underground damage-prevention law is the <strong>Underground Facility Damage Prevention and Safety Act</strong>, Chapter 556, Florida Statutes. It is administered through <strong>Sunshine 811</strong> (Sunshine State One Call of Florida, Inc.), the state's free notification system. Anyone planning to excavate, including contractors, utility crews, and homeowners, notifies Sunshine 811 by calling <strong>811</strong> or submitting a ticket online, and member utilities are then notified to mark their buried facilities.</p>
<h3>Timing: at least 2 full business days</h3>
<ul>
  <li><strong>On land:</strong> notify Sunshine 811 <strong>not less than 2 full business days</strong> before beginning excavation or demolition (Fla. Stat. &sect; 556.105(1)(a)). The day you request the ticket, weekends, and holidays do not count toward the two full business days.</li>
  <li><strong>Under state waters:</strong> notify at least <strong>10 full business days</strong> before excavation or demolition beneath the waters of the state.</li>
  <li><strong>Ticket validity:</strong> the information you provide is valid for <strong>30 calendar days</strong> after the date it is provided, not counting the notice date (&sect; 556.105(1)(c)).</li>
  <li><strong>Every dig:</strong> notify 811 each time you dig, even where lines were marked before, because erosion, roots, and utility work can change what is buried.</li>
</ul>
<h3>Marks, positive response, and waiting</h3>
<p>Member operators that have facilities near the proposed excavation generally must mark the horizontal route to within 24 inches of the outer edge of either side of the facility within 2 full business days after receiving the notification, and must provide a <strong>positive response</strong> to the system within that time indicating the status of their marking (&sect; 556.105(5)(a) and (9)(a)). An excavator generally must wait until each member operator's facilities have been marked or located, until notified that no member operator has facilities in the area, or until the marking time has passed, whichever comes first (&sect; 556.105(6)(a)). Check every member's response on your ticket rather than assuming unmarked means clear. Note that state-owned underground facilities in a state highway right-of-way are treated differently under &sect; 556.105(5), so coordinate with the agency or its contractors on FDOT projects.</p>
<h3>The tolerance zone and vacuum excavation</h3>
<p>When excavation takes place within the <strong>tolerance zone</strong> (generally 24 inches from the outer edge of either side of an underground facility), Florida law requires increased caution. Section 556.105(5)(c) says that protection requires <strong>hand digging, pot holing, soft digging, vacuum excavation methods, or other similar procedures</strong> to identify underground facilities, and that any mechanized equipment used within the tolerance zone must be supervised by the excavator. This is one reason hydro excavation is widely used for potholing and daylighting on Florida utility, road, and site projects.</p>
<h3>If a line is hit</h3>
<p>Stop work, keep people away, and notify the facility owner using the contact information on your ticket. If natural gas or another hazardous material is released, call 911 and evacuate the area.</p>
<p class="small muted">Sources checked December 25, 2026: Fla. Stat. &sect; 556.105 (Online Sunshine) and Sunshine 811 FAQs. General information only, not legal advice. Confirm current requirements with Sunshine 811 and the authority having jurisdiction.</p>
</article>

<article class="guide" id="public-vs-private-locating">
<h2>Public 811 Marks vs. Private Utility Locating</h2>
<p>A Sunshine 811 ticket notifies <strong>member operators</strong>, and those operators mark only the facilities <strong>they own</strong>. Sunshine 811 notes that member utilities mark only their own facilities and that <strong>private facilities are the property owner's responsibility</strong>. So a completed 811 ticket does not guarantee that every buried line on a site has been marked.</p>
<h3>What 811 typically covers</h3>
<ul>
  <li>Facilities owned by member utilities, such as electric distribution, natural gas, telephone and fiber, cable, and public water and sewer mains, up to the point where ownership changes.</li>
  <li>Marks that show an <em>approximate</em> horizontal location. Depth is generally not marked, which is one reason crews pothole to confirm depth before crossing a line.</li>
</ul>
<h3>What is often private and not marked by 811</h3>
<ul>
  <li>Lines on the customer side of the meter or service point, such as water and sewer laterals serving a building.</li>
  <li>Irrigation systems, site lighting and electrical feeds to signs, gates, or outbuildings.</li>
  <li>Privately owned propane lines, septic lines and drainfields, and private fiber or communication lines between buildings.</li>
  <li>Abandoned or undocumented lines, and some facilities owned by entities that are not Sunshine 811 members.</li>
</ul>
<h3>Where private locating and SUE fit</h3>
<p>A <strong>private utility locator</strong> can investigate lines that 811 members do not mark, often using electromagnetic locating, ground-penetrating radar, or similar tools. On engineering and design projects, <strong>subsurface utility engineering (SUE)</strong> investigations designate and, where needed, expose utilities to document their horizontal and vertical position; exposure is commonly done by vacuum excavation. Many Florida hydrovac companies also offer private locating or SUE, so check each listing's services. Private locating does not replace the 811 ticket: notify Sunshine 811 as required and use private locating in addition where private lines may exist.</p>
<p>Use the <a href="/#hydrovac-estimator">Hydrovac Cost &amp; Truck-Hour Estimator</a> for an illustrative planning range, or <a href="/#quote-request">request free local quotes</a> from companies serving your county.</p>
<p class="small muted">Sources checked December 25, 2026: Sunshine 811 homeowner FAQs and Fla. Stat. &sect; 556.105. General information only, not engineering or legal advice.</p>
</article>

<article class="guide" id="dbpr-cuc-license">
<h2>Florida Underground Utility Licensing: DBPR CUC vs. RU</h2>
<p>Florida licenses construction contractors through the Department of Business and Professional Regulation (DBPR). One license category is the <strong>underground utility and excavation contractor</strong>, defined in Fla. Stat. &sect; 489.105(3)(n). In general, that contractor's services are limited to the construction, installation, and repair, on public or private property, of main sanitary sewer collection systems, main water distribution systems, storm sewer collection systems, and the continuation of utility lines from the mains to a point of termination, whether by open excavation or methods such as directional drilling, boring, and other trenchless technologies. The definition also allows installing certain empty underground conduits under stated conditions.</p>
<h3>Certified (CUC) vs. Registered (RU)</h3>
<ul>
  <li><strong>Certified contractor (CUC):</strong> holds a certificate of competency issued by the state and may contract in any jurisdiction in Florida without meeting separate local competency requirements (&sect; 489.105).</li>
  <li><strong>Registered contractor (RU):</strong> has registered with the state based on meeting the competency requirements of a local jurisdiction, and may contract only in the jurisdictions for which the registration is issued (&sect; 489.105).</li>
</ul>
<h3>Does every hydrovac job need a CUC?</h3>
<p>Not necessarily in every case. Hydro excavation and vacuum truck work can be a service used to expose, clean, or remove material, and whether a particular project requires a licensed contractor depends on the scope of work, permits, and local rules. Underground utility installation and repair is commonly performed by contractors holding a CUC or RU license, while locating and SUE work may be performed by specialized locating or engineering firms. Some companies listed here display other license types, such as a general contractor license. Ask the company which license covers your scope, and confirm permit requirements with the local building or public works department.</p>
<h3>How to verify a license</h3>
<ol>
  <li>Open the official <a href="https://www.myfloridalicense.com/wl11.asp" target="_blank" rel="noopener noreferrer">Florida DBPR license search</a>.</li>
  <li>Search by license number, business name, or individual name.</li>
  <li>Check that the license is active, the license type matches the work, and the name matches the company you are hiring.</li>
  <li>Ask for proof of insurance, and for public projects check any owner or agency prequalification requirements.</li>
</ol>
<p class="small muted">Sources checked December 25, 2026: Fla. Stat. &sect; 489.105 (Online Sunshine) and the Florida DBPR license search. General information only, not legal advice. A listing on this site is not a license check or an endorsement.</p>
</article>

<article class="guide" id="hydrovac-vs-mechanical">
<h2>Hydro Excavation vs. Mechanical Digging in Florida's Sandy Soil</h2>
<p><strong>Hydro excavation</strong> (often called hydrovac or vacuum excavation) uses pressurized water to loosen soil and a high-powered vacuum to pull the soil and water into a debris tank. <strong>Mechanical digging</strong> uses buckets, augers, trenchers, or blades. Both have a place on Florida jobs; the choice usually depends on how close buried utilities are, access, soil and groundwater, and how much material must be moved.</p>
<h3>Why Florida conditions matter</h3>
<ul>
  <li><strong>Sandy soils:</strong> much of Florida has sandy soils that loosen readily with water, which suits hydro excavation for exposing lines. Sand can also slough into an open hole, so crews plan shoring or sloping for deeper excavations.</li>
  <li><strong>High water table:</strong> in many parts of Florida groundwater is close to the surface, so holes can fill with water. Vacuum trucks can remove water and slurry, but wet spoil is heavier and disposal can take longer.</li>
  <li><strong>Dense utility corridors:</strong> growing metros along I-4, I-75, I-95, and the Turnpike have crowded underground networks of fiber, power, gas, water, and sewer, where exposing lines before digging reduces strike risk.</li>
  <li><strong>Limestone and hard layers:</strong> where rock or compacted fill is present, water alone may be slow, and some crews use air excavation or mechanical methods instead.</li>
</ul>
<h3>Where hydro excavation is often chosen</h3>
<ul>
  <li>Potholing or daylighting to visually confirm the location and depth of a marked utility.</li>
  <li>Working inside the tolerance zone, where Florida law calls for hand digging, pot holing, soft digging, vacuum excavation, or similar procedures (&sect; 556.105(5)(c)).</li>
  <li>Slot trenching for narrow utility runs, exposing lines for repair, and digging around tree roots.</li>
  <li>Vacuum cleanout of storm drains, catch basins, culverts, and lift stations, and debris removal in tight or limited-access areas.</li>
</ul>
<h3>Where mechanical digging is often chosen</h3>
<ul>
  <li>Large-volume excavation, mass grading, and long open trenches where utilities are not in conflict.</li>
  <li>Rock excavation or heavy demolition where vacuum methods are inefficient.</li>
</ul>
<p>Many projects combine both: mechanical equipment for bulk digging away from utilities, and hydro excavation to expose and cross buried lines. Always notify <a href="https://sunshine811.com/" target="_blank" rel="noopener noreferrer">Sunshine 811</a> before digging, and follow the project engineer's and utility owner's requirements.</p>
<p class="small muted">General information only, not engineering advice. Soil, groundwater, and utility conditions vary by site.</p>
</article>
"""


def build_guides():
    toc = " · ".join(f'<a href="#{gid}">{e(t)}</a>' for gid, t in GUIDES)
    body = hero("Florida 811, Utility Locating & CUC Licensing Guides", "Florida Hydro Excavation Guides",
                "Plain-English guides for Florida contractors, utility crews, and project owners: Sunshine 811 and Chapter 556, public 811 marks vs. private utility locating, DBPR CUC vs. RU licensing, and hydro excavation vs. mechanical digging in Florida soil.")
    body += f"""<section class="section"><div class="wrap prose">
<p class="toc">{toc}</p>
<div class="note">These guides are general information, not legal or engineering advice. Always confirm requirements with Sunshine 811, the Florida DBPR, and the authority having jurisdiction.</div>
{GUIDE_BODY}
</div></section>"""
    body = body.replace('</div></section>', '</div></section>\n' + sister_card(), 1)
    return layout("guides/", "Florida Hydro Excavation Guides: Sunshine 811, Utility Locating & CUC Licensing",
                  "Florida hydro excavation guides: Sunshine 811 and Fla. Stat. Chapter 556, public 811 marks vs. private utility locating, DBPR CUC vs. RU underground utility licensing, and hydro excavation vs. mechanical digging in Florida's sandy soil.", body)




def legal_hero(kicker, title, lead, updated=None):
    return f"""<section class="page-hero"><div class="wrap">
<p class="kicker">{e(kicker)}</p>
<h1>{e(title)}</h1>
<p class="lead">{lead}</p>
<p class="verified">Effective / Last updated: {updated or UPDATED}</p>
</div></section>"""


def build_privacy():
    body = legal_hero("Your privacy", "Privacy Policy", "What information Hydrovac Florida may receive and how we use it.", updated="December 25, 2026")
    body += f"""<section class="section"><div class="wrap prose">
<h2>About this website</h2>
<p>Hydrovac Florida (<a href="{BASE_URL}">hydrovacflorida.com</a>) is a static informational website. It has <strong>no user accounts, no logins, and no payment processing</strong>. The hydrovac cost estimator runs entirely in your browser; the choices you make are not sent to us. You can browse every page without signing up or giving us personal information.</p>

<h2>Information we may collect</h2>
<ul>
  <li><strong>Emails you send us.</strong> If you email {CONTACT_LINK}, we receive your email address, anything you write, and any listing details you include (such as a business name, website, location, and services). We use this only to respond and to verify, update, correct, or remove listings.</li>
  <li><strong>Basic technical logs.</strong> Our hosting provider, GitHub Pages, may automatically record basic technical information such as IP addresses, browser type, and pages requested, for security and operations, under GitHub's own privacy practices.</li>
  <li><strong>Quote requests you submit.</strong> If you use the <strong>Request Free Local Quotes</strong> form on our homepage or a county page, the quote form runs locally in your browser and opens a pre-filled email in your own email app, addressed to {CONTACT_LINK}. No third-party form processor receives your data. Nothing reaches us unless you choose to send that email; if you do, we receive the name or company, email address or phone number, Florida county, service needed, and any job site details you entered (plus your email address, which your email app includes as the sender).</li>
  <li><strong>No analytics.</strong> We do not currently use analytics trackers.</li>
</ul>

<h2>How we use quote requests</h2>
<p>We use quote request information only to connect you with local Florida hydro excavation, hydrovac, vacuum truck, or utility locating companies serving your county so they can send you a quote, and to respond to you about your request. We may share the details you submitted with local companies serving your county for that purpose. We <strong>never sell</strong> your information to data brokers. You can email {CONTACT_LINK} anytime to ask us to delete your request, and we will delete it.</p>

<h2>No sale of personal data (Florida Digital Bill of Rights)</h2>
<p>We do <strong>not sell</strong> personal data, and we do <strong>not sell sensitive personal data</strong>, as those terms are used in the Florida Digital Bill of Rights, including Florida Statutes &sect; 501.715. If we add privacy-friendly analytics or advertising in the future, we will update this page to describe them.</p>

<h2>External links</h2>
<p>This directory links to third-party websites, including listed companies, Sunshine 811, and the Florida DBPR. Those sites have their own privacy policies and may use cookies, and we are not responsible for their practices.</p>

<h2>Audience &amp; children's privacy</h2>
<p>This site is intended for adults (18 and older), such as contractors, utility and construction professionals, property managers, and business owners. We do not knowingly collect personal information from children under 13 (COPPA). If you believe a child under 13 has sent us personal information, email {CONTACT_LINK} and we will delete it.</p>

<h2>Corrections and deletion</h2>
<p>You can ask us to correct or delete information you sent us (including a quote request), or to correct or remove a listing, at any time by emailing {CONTACT_LINK}.</p>

<h2>Changes to this policy</h2>
<p>If we change how the site handles information, we will update this page and the date above.</p>

<h2>Contact</h2>
<p>Privacy questions: {CONTACT_LINK}. See also our <a href="/terms/">Terms of Use &amp; Disclaimer</a> and <a href="/disclosure/">Sponsorship &amp; Listing Disclosure</a>.</p>
</div></section>"""
    return layout("privacy/", "Privacy Policy", "Privacy Policy for Hydrovac Florida: a static site with no accounts or payments, a browser-only quote form, no sale of personal data under Fla. Stat. 501.715, and contact details.", body)


def build_terms():
    body = legal_hero("Please read", "Terms of Use & Directory Disclaimer", "By using Hydrovac Florida, you agree to these terms.")
    body += f"""<section class="section"><div class="wrap prose">
<h2>Independent informational directory (no affiliation)</h2>
<p>Hydrovac Florida is an independent informational directory. It is <strong>not</strong> affiliated with, endorsed by, or sponsored by Sunshine 811 (Sunshine State One Call of Florida, Inc.), the Florida Department of Transportation (FDOT), the Florida Department of Business and Professional Regulation (DBPR), or any listed company. Organization and agency names appear only to help visitors identify official resources. All trademarks belong to their respective owners.</p>

<h2>Informational only</h2>
<p>The cost estimator, cost ranges, guides, and listing summaries are <strong>general informational content only</strong>. They are not professional, engineering, construction, utility locating, permitting, or legal advice. Excavation near buried utilities is hazardous. Laws, marking practices, and licensing requirements change over time. Confirm requirements with Sunshine 811, the utility owners, and the authority having jurisdiction, and consult qualified professionals when appropriate.</p>

<h2>No endorsement or license guarantee</h2>
<p>Listings are compiled from public information on each company's own website. We do <strong>not</strong> endorse any listed company, and we do <strong>not</strong> guarantee that any company is licensed, insured, or qualified. Being listed does not mean a company holds a Florida license. Where a listing shows a license number, it is the number the company displays on its own website. Verify licenses yourself on the <a href="{DBPR}" target="_blank" rel="noopener noreferrer">official Florida DBPR license search</a>, and check references and insurance before hiring.</p>

<h2>Estimates and third-party details ("AS IS")</h2>
<p>Cost ranges, estimator results, and company details are estimates or summaries as of their review date, may change without notice, and are provided <strong>"AS IS"</strong>. Confirm current pricing and details directly with the contractor.</p>

<h2>Quote requests</h2>
<p>The quote request form opens a pre-filled email in your own email app. Sending a request does not guarantee that any company will respond, and we are not a party to any agreement between you and a contractor.</p>

<h2>Photos</h2>
<p>Photos on this site come from Wikimedia Commons and are used under their respective Creative Commons licenses, credited in the site footer. They are illustrative and do not depict or endorse any listed company.</p>

<h2>Copyright / DMCA &amp; listing takedown</h2>
<ul>
  <li>Businesses that submit a listing confirm they are authorized to represent that business and permit us to display the submitted business information.</li>
  <li><strong>Listing corrections or removal:</strong> any business or trademark holder may email {CONTACT_LINK} at any time to claim, correct, or request prompt removal of a listing.</li>
  <li><strong>Copyright complaints:</strong> if you believe content on this site infringes your copyright, email {CONTACT_LINK} with the URL of the material, a description of the copyrighted work, your contact information, a statement that you have a good-faith belief the use is not authorized, a statement that the information in your notice is accurate, and your physical or electronic signature. We will review and respond promptly, including removing material where appropriate.</li>
  <li>We reserve the right to edit, decline, or remove any listing at our discretion.</li>
</ul>

<h2>External links</h2>
<p>Links to third-party websites are provided for convenience. We do not control and are not responsible for their content, availability, or practices.</p>

<h2>No warranties &amp; limitation of liability</h2>
<p>This website and its content are provided <strong>"AS IS"</strong> and "as available," without warranties of any kind, express or implied, including accuracy, completeness, or fitness for a particular purpose. To the fullest extent permitted by Florida law, Hydrovac Florida and its operators are not liable for any direct, indirect, incidental, special, or consequential loss or damage arising from your use of this site, reliance on its content, or dealings with any listed company or linked website.</p>

<h2>Indemnification</h2>
<p>You agree to indemnify and hold harmless Hydrovac Florida and its operators from any claims, losses, liabilities, and expenses (including reasonable attorneys' fees) arising out of your use of this site, your violation of these terms, or any listing information you submit, to the extent permitted by law.</p>

<h2>Governing law &amp; venue</h2>
<p>These terms are governed by the laws of the State of Florida, without regard to conflict-of-law rules. Any dispute arising out of or relating to this site or these terms shall be brought exclusively in the state or federal courts located in Hillsborough County, Florida, and you consent to the jurisdiction of those courts.</p>

<h2>Changes to these terms</h2>
<p>We may update these terms from time to time. Changes take effect when posted on this page.</p>

<h2>Contact</h2>
<p>Questions: {CONTACT_LINK}. See also our <a href="/privacy/">Privacy Policy</a> and <a href="/disclosure/">Sponsorship &amp; Listing Disclosure</a>.</p>
</div></section>"""
    return layout("terms/", "Terms of Use & Disclaimer", "Terms of Use and Directory Disclaimer for Hydrovac Florida: informational only, no endorsement or license guarantee, DMCA takedown, Florida law and Hillsborough County venue.", body)


def build_disclosure():
    body = legal_hero("Transparency", "Sponsorship & Listing Disclosure", "How Hydrovac Florida listings work and how the site may be supported, explained in plain English.")
    body += f"""<section class="section"><div class="wrap prose">
<div class="note"><strong>As of {UPDATED}:</strong> no paid, sponsored, or exclusive regional placements are currently active, and this site does not currently use affiliate links.</div>

<h2>Free for visitors and businesses</h2>
<p>The directory, estimator, and guides are free to use, and basic listings are free for Florida hydro excavation, hydrovac, vacuum truck, vacuum excavation, and subsurface utility locating companies.</p>

<h2>How listings are chosen</h2>
<p>Listings are compiled from public information on each company's own website and describe what that company states about its services and service area. Inclusion is not an endorsement, ranking, or license verification.</p>

<h2>Sponsored and exclusive regional placements</h2>
<p>We may offer paid, featured, or exclusive regional sponsor placements to hydrovac companies in the future. Our labeling policy:</p>
<ul>
  <li>Every paid listing will be clearly labeled <strong>"Sponsored"</strong> or <strong>"Paid Placement"</strong> on the listing itself, not only described as "Featured."</li>
  <li>Paid placement only means a company paid for visibility. It <strong>never</strong> means the company is licensed, insured, vetted, or endorsed by us.</li>
  <li>Payment will not change estimator results or guide content.</li>
</ul>

<h2>Quote requests</h2>
<p>If you send a quote request, we may share it with local companies serving your county so they can contact you with a quote. We never sell quote request information to data brokers. See our <a href="/privacy/">Privacy Policy</a>.</p>

<h2>Our approach</h2>
<p>We aim to list companies because they are useful to people looking for hydro excavation services in Florida, not because of any payment. If this changes, we will update this page.</p>

<h2>Contact</h2>
<p>Questions: {CONTACT_LINK}. See also our <a href="/privacy/">Privacy Policy</a> and <a href="/terms/">Terms of Use &amp; Disclaimer</a>.</p>
</div></section>"""
    return layout("disclosure/", "Sponsorship & Listing Disclosure", "Sponsorship and Listing Disclosure for Hydrovac Florida: free basic listings, how listings are chosen, and the Sponsored / Paid Placement labeling policy.", body)


def build_404():
    body = """<section class="section"><div class="wrap prose"><h1>Page not found</h1><p>That page doesn't exist. Try the <a href="/">homepage</a> or browse <a href="/counties/">all 67 counties</a>.</p></div></section>"""
    return layout("404", "Page not found", "Page not found.", body)


CSS = r""":root{--navy:#102336;--navy-2:#2b4258;--teal:#0369a1;--teal-d:#075985;--aqua:#e6f1f9;--sun:#d97706;--sun-d:#b45309;--bg:#f5f7f9;--ink:#1b2a38;--muted:#56677a;--line:#d8e0e7;--card:#fff;--radius:16px;--shadow:0 1px 2px rgba(16,35,54,.06),0 8px 24px rgba(16,35,54,.08)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.6;font-size:16px}
h1,h2,h3{color:var(--navy);line-height:1.2;margin:0 0 .5em;letter-spacing:-.01em}
h1{font-size:clamp(1.9rem,4.6vw,3rem)}h2{font-size:clamp(1.4rem,3vw,1.9rem)}h3{font-size:1.15rem}
a{color:var(--teal-d)}a:hover{color:var(--navy)}
.wrap{max-width:1140px;margin:0 auto;padding:0 18px}
.skip{position:absolute;left:-999px;top:0;background:#fff;padding:8px 12px;z-index:10}.skip:focus{left:8px}
.site-header{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
.header-inner{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding-top:10px;padding-bottom:10px}
.brand{display:flex;align-items:center;gap:9px;font-weight:800;color:var(--navy);text-decoration:none;font-size:1.12rem}
.logo{width:34px;height:34px;flex:none}
.nav{display:flex;gap:4px 14px;flex-wrap:wrap}
.nav a{color:var(--navy-2);text-decoration:none;font-weight:600;font-size:.94rem;padding:4px 2px;border-bottom:2px solid transparent}
.nav a:hover,.nav a[aria-current=page]{border-bottom-color:var(--teal);color:var(--navy)}
.hero{background:linear-gradient(150deg,#102336 0%,#163a57 50%,#0369a1 100%);color:#eef5fb;padding:48px 0 44px}
.hero h1{color:#fff}.hero .lead{color:#dbeaf6}
.hero-inner{display:grid;gap:28px;grid-template-columns:1fr}
@media(min-width:900px){.hero-inner{grid-template-columns:1.6fr 1fr;align-items:center}}
.kicker{text-transform:uppercase;letter-spacing:.08em;font-size:.78rem;font-weight:800;color:var(--teal-d);margin:0 0 8px}
.kicker-light{color:#fbbf24}
.lead{font-size:1.12rem;max-width:60ch}
.quick-jumps{display:flex;gap:10px;flex-wrap:wrap;margin-top:20px}
.county-jump{background:#fff;color:var(--ink);border-radius:var(--radius);padding:20px 22px;box-shadow:var(--shadow);display:grid;gap:10px}
.county-jump label{color:var(--navy)}
.county-jump a{color:var(--teal-d)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:10px 16px;border-radius:11px;font-weight:700;text-decoration:none;border:2px solid transparent;font-size:.95rem;cursor:pointer;font-family:inherit;min-height:44px}
.btn-sm{padding:7px 12px;font-size:.88rem;min-height:38px}
.btn-primary{background:var(--teal);color:#fff}.btn-primary:hover{background:var(--teal-d);color:#fff}
.btn-outline{border-color:var(--teal);color:var(--teal-d);background:#fff}.btn-outline:hover{background:var(--aqua)}
.btn-sun{background:#f59e0b;color:#102336}.btn-sun:hover{background:#fbbf24;color:#102336}
.btn-light{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.6);color:#fff}.btn-light:hover{background:#fff;color:var(--navy)}
.section{padding:42px 0}.section-alt{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.section[id],section[id]{scroll-margin-top:76px}
.page-hero{background:linear-gradient(160deg,#e6f1f9,#f5f7f9);padding:36px 0 28px;border-bottom:1px solid var(--line)}
.verified{display:inline-block;margin:6px 0 0;font-size:.85rem;color:var(--navy);background:#fff;border:1px solid var(--line);border-radius:999px;padding:2px 10px}
.tool{background:#fff;border:1px solid var(--line);border-radius:20px;padding:24px;box-shadow:var(--shadow)}
.section-alt .tool{background:var(--bg)}
.tool-head p:last-child{color:var(--muted);max-width:70ch}
.tool-grid{display:grid;gap:20px;grid-template-columns:1fr;margin-top:10px}
@media(min-width:820px){.tool-grid{grid-template-columns:1fr 1fr}}
.fields{display:grid;gap:14px;align-content:start}
label{display:grid;gap:5px;font-weight:600;color:var(--navy);font-size:.95rem}
input[type=number],select,input[type=search]{font:inherit;font-weight:400;padding:11px 13px;border:1.5px solid #b8c6d3;border-radius:10px;background:#fff;color:var(--ink);width:100%;min-height:44px}
input:focus,select:focus{outline:3px solid rgba(3,105,161,.28);border-color:var(--teal)}
.two{display:grid;gap:12px;grid-template-columns:1fr 1fr}
.radios{border:1.5px solid var(--line);border-radius:10px;padding:8px 12px 10px;margin:0;display:grid;gap:6px}
.radios legend{font-weight:700;color:var(--navy);font-size:.92rem;padding:0 4px}
.radios label{display:flex;align-items:center;gap:8px;font-weight:500;color:var(--ink)}
.radios.two{grid-template-columns:1fr}
fieldset.two{grid-template-columns:1fr}
.volume-helper{background:var(--aqua);border-radius:10px;padding:8px 12px}
.volume-helper summary{cursor:pointer;font-weight:600;color:var(--teal-d)}
.helper-grid{display:grid;gap:10px;grid-template-columns:repeat(3,1fr);margin-top:10px}
.linklike{background:none;border:0;color:var(--teal-d);font:inherit;font-weight:700;text-decoration:underline;cursor:pointer;padding:0}
.result{background:linear-gradient(160deg,#f3f8fc,#e6f1f9);border:1px solid #c3dced;border-radius:14px;padding:18px 20px}
.result h3{margin-bottom:.4em}
.big{font-size:clamp(1.8rem,4vw,2.4rem);font-weight:800;color:var(--teal-d);line-height:1.1;margin:.1em 0}
.result-row{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:8px 0 12px}
.result-box{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.result-box small{display:block;margin-top:4px;color:var(--muted)}
.result-box span{display:block;font-size:.8rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:700}
.reminder{background:#fff8e6;border:1px solid #f3d58a;border-radius:10px;padding:10px 12px;font-size:.92rem;margin-top:10px}
.breakdown{width:100%;border-collapse:collapse;font-size:.95rem;background:#fff;border-radius:10px;overflow:hidden}
.breakdown th,.breakdown td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left}
.breakdown td:last-child,.breakdown th:last-child{text-align:right;white-space:nowrap}
.breakdown tfoot td{font-weight:800;color:var(--navy)}
.links-row{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.grid{display:grid;gap:18px;grid-template-columns:1fr}
@media(min-width:640px){.grid-3,.grid-4{grid-template-columns:repeat(2,1fr)}}
@media(min-width:960px){.grid-3{grid-template-columns:repeat(3,1fr)}.grid-4{grid-template-columns:repeat(4,1fr)}}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:18px;box-shadow:var(--shadow);display:flex;flex-direction:column}
.card h3{margin-bottom:.3em}.card p{margin:.35em 0}
.card-top{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
.badge{display:inline-block;font-size:.75rem;font-weight:700;padding:2px 9px;border-radius:999px;background:var(--aqua);color:var(--teal-d)}
.badge-muted{background:#eef1f4;color:#56677a}
.meta{color:var(--muted);font-size:.9rem}.meta a{color:var(--muted)}
.chips{list-style:none;display:flex;gap:6px;flex-wrap:wrap;padding:0;margin:6px 0 0}
.chips li{font-size:.76rem;background:#f1f5f8;border:1px solid var(--line);border-radius:6px;padding:1px 7px;color:#33485c}
.card-actions{margin-top:auto;padding-top:12px;display:flex;gap:8px;flex-wrap:wrap}
.guide-card{text-decoration:none;color:var(--ink);border-top:4px solid var(--teal)}
.guide-card:hover{border-color:var(--sun-d)}
.guide-card p{color:var(--muted);font-size:.93rem}
.more{margin-top:auto;font-weight:700;color:var(--teal-d)}
.county-grid{display:grid;gap:10px;grid-template-columns:repeat(2,1fr);margin-top:12px}
@media(min-width:640px){.county-grid{grid-template-columns:repeat(3,1fr)}}
@media(min-width:960px){.county-grid{grid-template-columns:repeat(5,1fr)}}
.county-card{display:flex;flex-direction:column;background:#fff;border:1px dashed #b8c6d3;border-radius:12px;padding:10px 12px;text-decoration:none;color:var(--ink)}
.county-card.has{border:1.5px solid var(--teal);background:#f0f7fc}
.county-card:hover{box-shadow:var(--shadow)}
.county-name{font-weight:700;color:var(--navy)}
.county-count{font-size:.8rem;color:var(--muted)}
.search{max-width:420px;margin:4px 0 10px}
.note{background:#eef3f7;border:1px solid #cdd9e3;border-radius:12px;padding:12px 16px;margin:0 0 18px}
.note-license{background:#fff8e6;border-color:#f3d58a}
.callout{display:flex;gap:18px;align-items:center;justify-content:space-between;flex-wrap:wrap;background:var(--navy);color:#fff;border-radius:var(--radius);padding:24px 26px}
.callout h2,.callout h3{color:#fff;margin-bottom:.2em}.callout p{margin:0;color:#dbe6ef}
.callout a:not(.btn){color:#fcd34d}
.callout-actions{display:flex;gap:10px;flex-wrap:wrap}
.callout .btn-light{border-color:rgba(255,255,255,.6)}
.callout-empty{margin:8px 0 18px}
.empty{padding:20px;text-align:center;color:var(--muted)}
.nearby{font-size:.93rem}
.prose{max-width:900px}.prose ul,.prose ol{padding-left:1.3em}.prose li{margin:.3em 0}
.guide{padding:18px 0;border-bottom:1px solid var(--line);scroll-margin-top:80px}
.guide:last-child{border-bottom:0}
.toc{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 14px}
.small{font-size:.88rem}.muted{color:var(--muted)}
.site-footer{background:var(--navy);color:#dbe6ef;padding:30px 0;margin-top:20px;font-size:.92rem}
.site-footer a{color:#fcd34d}.footer-brand{font-weight:800;color:#fff;font-size:1.05rem;margin:0 0 6px}
.footer-legal{margin-top:4px}
[hidden]{display:none!important}

/* B2B industrial additions */
.kicker{color:var(--teal-d)}
.check{display:flex;align-items:flex-start;gap:10px;font-weight:600;color:var(--navy);background:var(--bg);border:1.5px solid var(--line);border-radius:10px;padding:10px 12px;cursor:pointer}
.check input[type=checkbox]{width:20px;height:20px;margin:2px 0 0;accent-color:var(--teal);flex:none;cursor:pointer}
.check:has(input:checked){border-color:var(--teal);background:var(--aqua)}
.range{letter-spacing:-.01em;font-variant-numeric:tabular-nums}
.spec-block{background:#fff;border:1px solid var(--line);border-left:4px solid var(--teal);border-radius:12px;padding:12px 14px;margin:10px 0}
.spec-block p{margin:.2em 0 0}
.spec-label{display:block;font-size:.76rem;text-transform:uppercase;letter-spacing:.06em;font-weight:800;color:var(--teal-d)}
.section-sister{padding:8px 0 30px}
.sister{display:flex;gap:14px 20px;align-items:center;justify-content:space-between;flex-wrap:wrap;background:linear-gradient(135deg,#fffbeb,#fef3c7);border:1px solid #f3d58a;border-radius:var(--radius);padding:18px 22px}
.sister .kicker{margin-bottom:4px}
.sister-text{margin:0;font-size:1.05rem;color:var(--navy);font-weight:600}
.sister-text a{color:var(--teal-d)}
.quote-card{background:#fff;border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);padding:24px 22px;display:grid;gap:18px}
@media(min-width:900px){.quote-card{grid-template-columns:1fr 1.5fr;padding:30px 32px}}
.quote-form{display:grid;gap:14px}
.quote-form input[type=text],.quote-form textarea{font:inherit;font-weight:400;padding:11px 13px;border:1.5px solid #b8c6d3;border-radius:10px;background:#fff;color:var(--ink);width:100%;min-height:44px}
.quote-form textarea{resize:vertical;min-height:90px}
.quote-form .two{display:grid;gap:12px;grid-template-columns:1fr}
@media(min-width:640px){.quote-form .two{grid-template-columns:1fr 1fr}}
.quote-consent{margin:0;color:var(--muted)}
.quote-submit{justify-self:start}
.quote-fallback{margin:0}
.quote-noscript{margin:0}
.quote-status{background:var(--aqua);border:1.5px solid var(--teal);border-radius:12px;padding:14px 16px;color:var(--ink)}
.quote-status[hidden]{display:none}
.quote-status p{margin:0 0 10px}
.quote-status-actions{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.quote-status .quote-copy-done{font-weight:600;color:var(--teal-d)}
.quote-status textarea.quote-copy-fallback{width:100%;margin-top:10px;font:inherit;font-size:.9rem;padding:8px 10px;border:1px solid var(--line);border-radius:8px}


/* Hydrovac photos, hero, estimator slider */
.hero-side{display:grid;gap:16px}
.hero-photo{margin:0;background:#fff;border-radius:var(--radius);overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.28);border:3px solid rgba(255,255,255,.85)}
.hero-photo img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;object-position:50% 55%}
.hero-photo figcaption{padding:10px 14px;font-size:.82rem;color:#33485c;line-height:1.45}
.hero-photo .credit,.photo-card .credit{display:block;margin-top:4px;color:var(--muted);font-size:.76rem}
.hero .county-jump{box-shadow:0 10px 30px rgba(0,0,0,.22)}
.photo-grid{display:grid;gap:18px;grid-template-columns:1fr;margin-top:14px}
@media(min-width:760px){.photo-grid{grid-template-columns:1fr 1fr}}
.photo-card{margin:0;background:#fff;border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;box-shadow:var(--shadow)}
.photo-card img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}
.photo-card figcaption{padding:12px 16px;font-size:.93rem;color:var(--ink)}
.photo-strip{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
input[type=range]{width:100%;accent-color:var(--teal);height:32px;cursor:pointer}
output{font-weight:800;color:var(--teal-d)}
.footer-credits{font-size:.82rem;color:#b9c8d6}
.sister{border-left:5px solid var(--sun)}

"""

JS = r"""(function(){
  "use strict";
  function $(id){return document.getElementById(id);}
  function num(id){var el=$(id); if(!el) return NaN; var v=parseFloat(el.value); return isFinite(v)?v:NaN;}
  function fmt(n,d){return n.toLocaleString("en-US",{maximumFractionDigits:d===undefined?0:d,minimumFractionDigits:d===undefined?0:d});}
  function money(n){return "$"+fmt(Math.round(n/10)*10);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}

  // County jump
  var jump=$("county-jump");
  if(jump){jump.addEventListener("submit",function(ev){ev.preventDefault();var v=$("county-select").value; if(v){window.location.href=v;}});}

  // County filter
  var cf=$("county-filter"), grid=$("county-grid");
  if(cf&&grid){cf.addEventListener("input",function(){
    var q=cf.value.trim().toLowerCase(), shown=0;
    grid.querySelectorAll(".county-card").forEach(function(c){var ok=!q||c.getAttribute("data-county").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("county-empty").hidden=shown>0;
  });}

  // Listing filter
  var lf=$("listing-filter"), lg=$("listing-grid");
  if(lf&&lg){lf.addEventListener("input",function(){
    var q=lf.value.trim().toLowerCase(), shown=0;
    lg.querySelectorAll(".listing").forEach(function(c){var ok=!q||c.getAttribute("data-search").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("listing-empty").hidden=shown>0;
  });}


  // Hydrovac cost & truck-hour estimator (illustrative 2026 Florida B2B planning ranges)
  var JOBS={
    pothole:{label:"Utility potholing / daylighting", rate:[325,475], min:2, disp:[150,400]},
    slot:{label:"Slot trenching / narrow dig", rate:[350,525], min:3, disp:[200,500]},
    cleanout:{label:"Storm drain / lift station / culvert vac-truck cleanout", rate:[300,450], min:2, disp:[175,450]},
    emergency:{label:"Emergency utility expose / 24-7 dispatch", rate:[425,650], min:3, disp:[200,500]}
  };
  var MOB=[150,350];
  var ef=$("est-form");
  function renderEst(){
    var out=$("est-result"); if(!out||!$("est-job")) return;
    var job=JOBS[$("est-job").value]||JOBS.pothole;
    var hEl=$("est-hours"), hours=parseInt(hEl.value,10); if(!isFinite(hours)) hours=4;
    hours=Math.min(12,Math.max(2,hours));
    var outH=$("est-hours-out"); if(outH) outH.textContent=hours;
    var disp=$("est-disposal").checked;
    var billed=Math.max(hours,job.min);
    var truckLo=job.rate[0]*billed, truckHi=job.rate[1]*billed;
    var rows='<tr><td>Truck time: '+esc(job.label)+'<br><small class="muted">'+billed+' billed hr'+(billed!==1?'s':'')+' at '+money(job.rate[0])+' – '+money(job.rate[1])+' per truck hour'+(billed>hours?' (includes a '+job.min+'-hour minimum)':'')+'</small></td><td>'+money(truckLo)+' – '+money(truckHi)+'</td></tr>';
    var lo=truckLo, hi=truckHi;
    if(disp){
      rows+='<tr><td>Dump / disposal fees<br><small class="muted">Depends on debris volume and distance to an approved disposal site</small></td><td>+ '+money(job.disp[0])+' – '+money(job.disp[1])+'</td></tr>';
      rows+='<tr><td>Travel mobilization<br><small class="muted">Getting the truck and crew to and from the job site</small></td><td>+ '+money(MOB[0])+' – '+money(MOB[1])+'</td></tr>';
      lo+=job.disp[0]+MOB[0]; hi+=job.disp[1]+MOB[1];
    }
    out.innerHTML='<h3>Illustrative 2026 Florida planning range</h3><div class="big range">'+money(lo)+' – '+money(hi)+'</div>'+
      '<p class="small muted">'+esc(job.label)+', '+hours+' on-site truck hour'+(hours!==1?'s':'')+(disp?', including disposal and mobilization.':', truck time only.')+'</p>'+
      '<table class="breakdown"><thead><tr><th>Item</th><th>Estimate</th></tr></thead><tbody>'+rows+'</tbody><tfoot><tr><td>Estimated total</td><td>'+money(lo)+' – '+money(hi)+'</td></tr></tfoot></table>'+
      '<div class="reminder"><strong>Before you dig:</strong> notify <a href="https://sunshine811.com/" target="_blank" rel="noopener noreferrer">Sunshine 811</a> at least 2 full business days before excavation. Inside the tolerance zone, Florida law calls for hand digging, pot holing, soft digging, vacuum excavation, or similar methods. Traffic control, night or weekend work, permits, and private locating are not included. See our <a href="/guides/#sunshine-811">Sunshine 811 guide</a>.</div>'+
      '<div class="links-row"><a class="btn btn-primary btn-sm" href="#quote-request">Request free local quotes</a></div>';
  }
  if(ef){
    ef.addEventListener("submit",function(ev){ev.preventDefault();renderEst();});
    ["est-job","est-disposal"].forEach(function(id){var el=$(id); if(el) el.addEventListener("change",renderEst);});
    var hr=$("est-hours"); if(hr) hr.addEventListener("input",renderEst);
    renderEst();
  }

  // Quote request form: build a pre-filled mailto: email locally (no third-party form service)
  function qval(form,name){var el=form.elements[name]; return el?String(el.value||"").trim():"";}
  function copyText(text,done,fallbackBox){
    function fallback(){
      var ta=fallbackBox;
      if(ta){ta.hidden=false; ta.value=text; ta.focus(); ta.select();
        try{ if(document.execCommand("copy")){ done("Copied!"); return; } }catch(e){}
        done("Select the text below and copy it.");
      } else { done("Copying isn't available in this browser."); }
    }
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){done("Copied!");},fallback);
    } else { fallback(); }
  }
  var qforms=document.querySelectorAll("form.quote-form");
  Array.prototype.forEach.call(qforms,function(form){
    form.addEventListener("submit",function(ev){
      ev.preventDefault();
      var missing=null;
      ["name","contact","county","service"].forEach(function(n){
        var el=form.elements[n]; if(!el) return;
        var ok=qval(form,n)!=="";
        if(el.setCustomValidity) el.setCustomValidity(ok?"":"Please fill out this field.");
        if(!ok&&!missing) missing=el;
      });
      if(missing){ if(form.reportValidity) form.reportValidity(); else missing.focus(); return; }
      var to=form.getAttribute("data-quote-to");
      var kind=form.getAttribute("data-quote-kind")||"Quote";
      var name=qval(form,"name"), contact=qval(form,"contact"), county=qval(form,"county"), service=qval(form,"service"), details=qval(form,"details");
      var subj=county+" "+kind+" Quote Request";
      var body="Hello,\n\nI would like to request a free local quote.\n\n"+
        "Name: "+name+"\n"+
        "Contact (email or phone): "+contact+"\n"+
        "County: "+county+"\n"+
        "Service needed: "+service+"\n"+
        "Project details: "+(details||"(none provided)")+"\n\n"+
        "Thank you!";
      var href="mailto:"+to+"?subject="+encodeURIComponent(subj)+"&body="+encodeURIComponent(body);
      var status=form.querySelector(".quote-status");
      if(status){
        status.innerHTML='<p>Your email app should open with your quote request pre-filled to <strong>'+esc(to)+'</strong>. Didn\'t open? <a class="quote-open-link" href="'+esc(href)+'">Open email link</a> or tap <strong>Copy request text</strong> below.</p>'+
          '<div class="quote-status-actions"><button type="button" class="btn btn-primary btn-sm quote-copy">Copy request text</button><span class="quote-copy-done" aria-live="polite"></span></div>'+
          '<textarea class="quote-copy-fallback" rows="7" readonly hidden aria-label="Quote request text"></textarea>';
        status.hidden=false;
        var btn=status.querySelector(".quote-copy");
        var full="To: "+to+"\nSubject: "+subj+"\n\n"+body;
        btn.addEventListener("click",function(){
          copyText(full,function(msg){status.querySelector(".quote-copy-done").textContent=msg;},status.querySelector(".quote-copy-fallback"));
        });
      }
      window.location.href=href;
    });
    form.addEventListener("input",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
    form.addEventListener("change",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
  });
})();
"""

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="10" fill="#102336"/>'
        '<path d="M6 27h17l3-9h6v9h2" fill="none" stroke="#e2e8f0" stroke-width="2.2" stroke-linejoin="round"/>'
        '<circle cx="12" cy="30" r="2.6" fill="#f59e0b"/><circle cx="27" cy="30" r="2.6" fill="#f59e0b"/>'
        '<path d="M9 22c0-5 4-8 9-8" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M31 8v9" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round"/><path d="M28.5 14.5 31 18l2.5-3.5" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def write(path, content):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    if path.endswith(".html"):
        content = add_jsonld(path, content)
    p.write_text(content, encoding="utf-8")


def main():
    listings = load_listings()
    groups = by_county(listings)
    _LD_GROUPS.clear()
    _LD_GROUPS.update(groups)
    write("index.html", build_index(listings, groups))
    write("counties/index.html", build_counties_hub(groups))
    for slug, name, region in COUNTIES:
        write(f"counties/{slug}/index.html", build_county_page(slug, name, region, groups.get(slug, [])))
    write("guides/index.html", build_guides())
    write("privacy/index.html", build_privacy())
    write("terms/index.html", build_terms())
    write("disclosure/index.html", build_disclosure())
    write("404.html", build_404())
    write("assets/style.css", CSS)
    write("assets/app.js", JS)
    write("assets/favicon.svg", FAVICON)
    write(".nojekyll", "")

    paths = ["", "counties/", "guides/", "privacy/", "terms/", "disclosure/"]
    paths += [f"counties/{slug}/" for slug, _, _ in COUNTIES]
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join(f"  <url><loc>{html.escape(BASE_URL + p)}</loc></url>\n" for p in paths) + "</urlset>\n")
    write("sitemap.xml", sitemap)
    write("llms.txt", build_llms_txt(listings, groups))
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n")
    covered = sum(1 for slug, _, _ in COUNTIES if groups.get(slug))
    print(f"done: {len(COUNTIES)} county pages, {len(paths) + 1} HTML pages, {len(listings)} listings across {covered} counties")


if __name__ == "__main__":
    main()
