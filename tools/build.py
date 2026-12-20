#!/usr/bin/env python3
"""Theatrum Tech: face tot site-ul din data/companies.json (sursa datelor).

Pagini: prima pagină (harta, categoriile, lista cu filtre), câte o pagină pentru fiecare companie, categorie și țară,
alternativele europene la serviciile mari, despre, 404; plus companies.json, companies.csv, feed.xml, sitemap.xml,
robots.txt, .htaccess. Folosire, din rădăcina proiectului: python3 tools/build.py"""
import csv
import hashlib
import html
import io
import json
import os
import re
import subprocess
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://theatrum.thinkopen.ro"
NAME = "Theatrum Tech"
TAGLINE = "The atlas of European technology"
REPO_GITHUB = "https://github.com/ThinkRoot99/Theatrum-Tech"
EMAIL = "contact@thinkopen.ro"
AZI = date.today().isoformat()

D = json.load(open(os.path.join(ROOT, "data", "companies.json"), encoding="utf-8"))
CATS = D["categories"]
CO = sorted(D["companies"], key=lambda c: c["name"].lower())
BY_SLUG = {c["slug"]: c for c in CO}

# Țările Europei: numele și locul pe harta din pătrățele (coloana, rândul).
TARI = {
    "IS": ("Iceland", 0, 0), "NO": ("Norway", 4, 0), "SE": ("Sweden", 5, 0), "FI": ("Finland", 6, 0),
    "IE": ("Ireland", 0, 1), "GB": ("United Kingdom", 1, 1), "DK": ("Denmark", 4, 1), "EE": ("Estonia", 6, 1), "RU": None,
    "NL": ("Netherlands", 3, 2), "DE": ("Germany", 4, 2), "PL": ("Poland", 5, 2), "LV": ("Latvia", 6, 2), "BY": ("Belarus", 7, 2),
    "BE": ("Belgium", 2, 3), "LU": ("Luxembourg", 3, 3), "CZ": ("Czechia", 4, 3), "SK": ("Slovakia", 5, 3), "LT": ("Lithuania", 6, 3), "UA": ("Ukraine", 7, 3),
    "FR": ("France", 2, 4), "CH": ("Switzerland", 3, 4), "AT": ("Austria", 4, 4), "HU": ("Hungary", 5, 4), "RO": ("Romania", 6, 4), "MD": ("Moldova", 7, 4),
    "PT": ("Portugal", 0, 5), "ES": ("Spain", 1, 5), "MC": ("Monaco", 2, 5), "IT": ("Italy", 3, 5), "SI": ("Slovenia", 4, 5), "HR": ("Croatia", 5, 5), "RS": ("Serbia", 6, 5), "BG": ("Bulgaria", 7, 5),
    "AD": ("Andorra", 1, 6), "MT": ("Malta", 3, 6), "BA": ("Bosnia and Herzegovina", 4, 6), "ME": ("Montenegro", 5, 6), "MK": ("North Macedonia", 6, 6), "GR": ("Greece", 7, 6),
    "AL": ("Albania", 5, 7), "CY": ("Cyprus", 8, 7),
}
TARI = {k: v for k, v in TARI.items() if v}
ALTE = {"US": "United States", "CN": "China", "HK": "Hong Kong", "JP": "Japan", "KR": "South Korea"}


def tara(cod):
    return TARI[cod][0] if cod in TARI else ALTE.get(cod, cod)


def e(s):
    return html.escape(str(s), quote=True)


def amprenta(path):
    with open(os.path.join(ROOT, path), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]


def scrie(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def ultima_schimbare(path):
    """Ziua în care s-a schimbat ultima dată pagina: din git; azi, dacă are schimbări încă nesalvate."""
    git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout.strip()
    if git("status", "--porcelain", "--", path):
        return AZI
    return git("log", "-1", "--format=%cs", "--", path) or AZI


# ------------------------------------------------------------------ bucăți comune

STARS = "".join(
    f'<circle cx="{16 + 11 * __import__("math").cos(i * 0.5236):.2f}" cy="{16 + 11 * __import__("math").sin(i * 0.5236):.2f}" r="1.7"/>'
    for i in range(12))
LOGO = f'<svg class="sigla" viewBox="0 0 32 32" aria-hidden="true"><g>{STARS}</g><path d="M11 12h10M16 12v10" /></svg>'


def head(title, description, path, ld=None, og_type="website", robots=None):
    url = f"{SITE}/{path}" if path != "index.html" else f"{SITE}/"
    if path.endswith("/index.html"):
        url = f"{SITE}/{path[:-len('index.html')]}"
    if len(title) > 60 and title.endswith(f" · {NAME}"):   # Google taie titlurile lungi: întâi pleacă numele site-ului
        title = title[: -len(f" · {NAME}")]
    lds = "".join(f'\n<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{f'<meta name="robots" content="{robots}">' if robots else f'<link rel="canonical" href="{url}">'}
<link rel="alternate" type="application/atom+xml" title="{NAME}: new entries" href="/feed.xml">
<link rel="icon" href="/assets/img/theatrum.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<meta name="theme-color" content="#f3f5f9" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0a1226" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/serif-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/sans-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/style.css?v={amprenta("assets/css/style.css")}">
<script src="/assets/js/tema.js?v={amprenta("assets/js/tema.js")}"></script>
<script src="/assets/js/main.js?v={amprenta("assets/js/main.js")}" defer></script>{lds}
</head>
<body>
<a class="sari" href="#continut">Skip to content</a>
'''


def antet(activ=""):
    nav = [("/#atlas", "Atlas", "atlas"), ("/alternatives.html", "Alternatives", "alternatives"), ("/countries.html", "Countries", "countries"), ("/about.html", "About", "about")]
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if k == activ else ""}>{t}</a>' for h, t, k in nav)
    links += f'<a class="adauga" href="/suggest.html"{" aria-current=\"page\"" if activ == "suggest" else ""}>Suggest<span> a company</span></a>'
    return f'''<header class="sus">
  <div class="w">
    <a class="marca" href="/">{LOGO}<span>Theatrum <em>Tech</em></span></a>
    <nav aria-label="Main">{links}</nav>
    <button class="tema" type="button" aria-label="Light or dark"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z"/></svg></button>
  </div>
</header>
'''


def subsol():
    return f'''<footer>
  <div class="w">
    <nav aria-label="Footer"><a href="/#atlas">Atlas</a><a href="/alternatives.html">Alternatives</a><a href="/countries.html">Countries</a><a href="/about.html">About</a><a href="/suggest.html">Suggest a company</a><a href="mailto:{EMAIL}">Contact</a><a href="/privacy.html">Privacy</a><a href="{REPO_GITHUB}">Source code</a><a href="/companies.json">JSON</a><a href="/companies.csv">CSV</a><a href="/feed.xml">RSS</a></nav>
    <p>Copyleft <span class="copyleft" aria-hidden="true">©</span> 2026 · {NAME} · A <a href="https://thinkopen.ro/">ThinkOpen</a> project.</p>
    <p>Data under CC BY-NC-SA 4.0, code under the MIT licence. Names and logos belong to their owners.</p>
  </div>
</footer>
</body>
</html>
'''


def pagina(path, title, description, corp, activ="", ld=None, og_type="website", robots=None):
    scrie(path, head(title, description, path, ld, og_type, robots) + antet(activ) + f'<main id="continut">\n{corp}\n</main>\n' + subsol())


def os_text(c):
    return {"yes": "Open source", "partly": "Partly open source", "no": "Proprietary"}[c["open_source"]]


def steag(cod):
    """Steagul, din cele două litere regionale (emoji); fără imagini."""
    return "".join(chr(0x1F1E6 + ord(ch) - 65) for ch in cod)


def card(c, nr=None):
    """O fișă din atlas, pentru liste."""
    insigne = []
    if c["open_source"] == "yes":
        insigne.append('<span class="ins ins-os">open source</span>')
    elif c["open_source"] == "partly":
        insigne.append('<span class="ins ins-os-p">partly open</span>')
    if c["self_hostable"]:
        insigne.append('<span class="ins ins-sh">self-hostable</span>')
    if c["owner"]:
        insigne.append(f'<span class="ins ins-prop" title="Owned by {e(c["owner"]["name"])} ({e(tara(c["owner"]["country"]))})">owner: {e(tara(c["owner"]["country"]))}</span>')
    loc = e(tara(c["country"])) + (f' · {e(c["city"])}' if c["city"] else "")
    inl = f'<p class="fisa-inl">Instead of {e(", ".join(c["replaces"][:3]))}</p>' if c["replaces"] else ""
    cauta = " ".join([c["name"], c["description"], " ".join(c["products"]), " ".join(c["replaces"]), tara(c["country"]), c["city"], CATS[c["category"]]]).lower()
    return (f'<li class="fisa" data-cat="{c["category"]}" data-tara="{c["country"]}" data-os="{c["open_source"]}" data-sh="{int(c["self_hostable"])}" '
            f'data-an="{c["founded"] or ""}" data-adaugat="{c["added"]}" data-cauta="{e(cauta)}">'
            f'<a href="/company/{c["slug"]}.html">'
            f'<p class="fisa-cap"><span class="fisa-cat">{e(CATS[c["category"]])}</span>{f"<span class=\"fisa-nr\">No. {nr:03d}</span>" if nr else ""}</p>'
            f'<h3>{e(c["name"])}</h3>'
            f'<p class="fisa-loc"><span class="steag" aria-hidden="true">{steag(c["country"])}</span>{loc}{f" · est. {c["founded"]}" if c["founded"] else ""}</p>'
            f'<p class="fisa-desc">{e(c["description"])}</p>{inl}'
            f'<p class="fisa-ins">{"".join(insigne)}</p></a></li>')


def harta(numar, link=True, activ=None):
    """Europa din pătrățele: fiecare țară e un pătrat, mai plin cu cât are mai multe intrări."""
    m = max(numar.values() or [1])
    L, G = 54, 6
    out = []
    for cod, (nume, x, y) in sorted(TARI.items(), key=lambda t: (t[1][2], t[1][1])):
        n = numar.get(cod, 0)
        cls = "t" + (" t-are" if n else "") + (" t-activ" if cod == activ else "")
        lvl = 0 if not n else 1 + min(4, round(4 * n / m))
        px, py = x * (L + G), y * (L + G)
        bloc = (f'<rect x="{px}" y="{py}" width="{L}" height="{L}" rx="6" class="niv{lvl}"/>'
                f'<text x="{px + 8}" y="{py + 19}" class="cod">{cod}</text>'
                + (f'<text x="{px + L - 8}" y="{py + L - 9}" class="nr">{n}</text>' if n else ""))
        titlu = f"{nume}: {n} {'entry' if n == 1 else 'entries'}" if n else f"{nume}: no entries yet"
        if link and n:
            out.append(f'<a href="/country/{cod.lower()}.html" class="{cls}" aria-label="{e(titlu)}"><title>{e(titlu)}</title>{bloc}</a>')
        else:
            out.append(f'<g class="{cls}"><title>{e(titlu)}</title>{bloc}</g>')
    w, h = 9 * (L + G) - G, 8 * (L + G) - G
    return f'<svg class="harta" viewBox="-2 -2 {w + 4} {h + 4}" role="img" aria-label="Map of Europe: entries per country">{"".join(out)}</svg>'


def numar_pe_tari(lista):
    n = {}
    for c in lista:
        n[c["country"]] = n.get(c["country"], 0) + 1
    return n


def lista_fise(lista, numerotat=False):
    return '<ol class="fise">' + "".join(card(c, i + 1 if numerotat else None) for i, c in enumerate(lista)) + "</ol>"


def bc(*parti):
    """Firul de navigare și datele lui pentru motoarele de căutare."""
    items = [("Atlas", "/")] + list(parti)
    vizibil = " <span aria-hidden=\"true\">/</span> ".join(
        f'<a href="{h}">{e(t)}</a>' if h else f'<span aria-current="page">{e(t)}</span>' for t, h in items)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, **({"item": SITE + h} if h else {})} for i, (t, h) in enumerate(items)]}
    return f'<nav class="fir" aria-label="Breadcrumb">{vizibil}</nav>', ld


# ------------------------------------------------------------------ paginile

def prima():
    nt = numar_pe_tari(CO)
    os_n = sum(1 for c in CO if c["open_source"] == "yes")
    cats = "".join(
        f'<li><a href="/category/{k}.html"><span class="cat-n">{sum(1 for c in CO if c["category"] == k)}</span><span class="cat-t">{e(v)}</span></a></li>'
        for k, v in sorted(CATS.items(), key=lambda kv: kv[1]))
    opt_cat = "".join(f'<option value="{k}">{e(v)}</option>' for k, v in sorted(CATS.items(), key=lambda kv: kv[1]))
    opt_tara = "".join(f'<option value="{k}">{e(tara(k))} ({n})</option>' for k, n in sorted(nt.items(), key=lambda kv: tara(kv[0])))
    noi = sorted(CO, key=lambda c: (c["added"], c["name"]), reverse=True)[:4]
    corp = f'''<section class="erou">
  <div class="w erou-w">
    <div class="erou-text">
      <p class="supra">{TAGLINE}</p>
      <h1>Theatrum <em>Tech</em></h1>
      <p class="lead">Technology companies and projects from Europe, gathered in one place: where they are from, what they make, whether they are open source and which services they can replace.</p>
      <form class="cauta-mare" action="/" role="search"><label class="ascuns" for="q">Search the atlas</label><input id="q" name="q" type="search" placeholder="Search: email, cloud, maps, Gmail…" autocomplete="off"><button type="submit">Search</button></form>
      <dl class="cifre">
        <div><dt>entries</dt><dd>{len(CO)}</dd></div>
        <div><dt>countries</dt><dd>{len(nt)}</dd></div>
        <div><dt>categories</dt><dd>{len(CATS)}</dd></div>
        <div><dt>open source</dt><dd>{os_n}</dd></div>
      </dl>
    </div>
    <figure class="erou-harta">{harta(nt)}<figcaption>Each square is a country; the darker, the more entries. Choose one to see its companies.</figcaption></figure>
  </div>
</section>

<section class="sectiune">
  <div class="w">
    <h2 class="titlu-s"><span>Categories</span></h2>
    <ul class="categorii">{cats}</ul>
  </div>
</section>

<section class="sectiune" id="atlas">
  <div class="w">
    <h2 class="titlu-s"><span>The atlas</span></h2>
    <div class="filtre" hidden>
      <label><span>Category</span><select id="f-cat"><option value="">All categories</option>{opt_cat}</select></label>
      <label><span>Country</span><select id="f-tara"><option value="">All countries</option>{opt_tara}</select></label>
      <label class="bifa"><input type="checkbox" id="f-os"> <span>Open source</span></label>
      <label class="bifa"><input type="checkbox" id="f-sh"> <span>Self-hostable</span></label>
      <label><span>Sort</span><select id="f-ord"><option value="nume">A to Z</option><option value="nou">Recently added</option><option value="vechi">Oldest founded</option></select></label>
      <button type="button" id="f-gol" class="buton-mic">Reset</button>
    </div>
    <p class="rezultat" id="rezultat" aria-live="polite">{len(CO)} entries</p>
    {lista_fise(CO)}
    <p class="nimic" id="nimic" hidden>Nothing matches yet. <a href="/suggest.html">Suggest a company</a>.</p>
  </div>
</section>

<section class="sectiune noi">
  <div class="w">
    <h2 class="titlu-s"><span>Recently added</span></h2>
    <ul class="noi-lista">{"".join(f'<li><a href="/company/{c["slug"]}.html">{e(c["name"])}</a> <span>{e(tara(c["country"]))} · {e(CATS[c["category"]])}</span></li>' for c in noi)}</ul>
  </div>
</section>'''
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/", "description": TAGLINE,
           "inLanguage": "en", "publisher": {"@type": "Organization", "name": "ThinkOpen", "url": "https://thinkopen.ro/"},
           "potentialAction": {"@type": "SearchAction", "target": SITE + "/?q={query}", "query-input": "required name=query"}},
          {"@context": "https://schema.org", "@type": "Dataset", "name": f"{NAME}: European technology companies", "description":
           "Technology companies and projects from Europe, with country, city, category, licence and the services they replace.",
           "url": SITE + "/", "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/", "creator": {"@type": "Organization", "name": "ThinkOpen"},
           "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "/companies.json"},
                            {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + "/companies.csv"}]}]
    pagina("index.html", f"{NAME}: {TAGLINE}",
           f"An atlas of {len(CO)} technology companies and projects from {len(nt)} European countries: cloud, email, AI, chips, devices and more, with the services they replace.",
           corp, "atlas", ld)


def companie(c):
    fir, ld_fir = bc((CATS[c["category"]], f'/category/{c["category"]}.html'), (c["name"], None))
    fapte = [("Country", f'<a href="/country/{c["country"].lower()}.html">{steag(c["country"])} {e(tara(c["country"]))}</a>')]
    if c["city"]:
        fapte.append(("City", e(c["city"])))
    if c["founded"]:
        fapte.append(("Founded", str(c["founded"])))
    fapte.append(("Category", f'<a href="/category/{c["category"]}.html">{e(CATS[c["category"]])}</a>'))
    fapte.append(("Source code", e(os_text(c)) + (f' <span class="licenta">({e(c["license"])})</span>' if c["license"] else "")))
    fapte.append(("Self-hosting", "Yes, you can run it on your own server" if c["self_hostable"] else "No"))
    if c["owner"]:
        fapte.append(("Owner", f'{e(c["owner"]["name"])} ({e(tara(c["owner"]["country"]))})'))
    fapte.append(("Website", f'<a href="{e(c["url"])}" rel="noopener">{e(re.sub(r"^https?://(www\\.)?", "", c["url"]).rstrip("/"))}</a>'))
    dl = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in fapte)
    prod = "".join(f"<li>{e(p)}</li>" for p in c["products"])
    inl = ""
    if c["replaces"]:
        inl = ('<section class="bloc"><h2>A European alternative to</h2><ul class="etichete">'
               + "".join(f'<li><a href="/alternatives.html#{slug(r)}">{e(r)}</a></li>' for r in c["replaces"]) + "</ul></section>")
    aceeasi_cat = [x for x in CO if x["category"] == c["category"] and x["slug"] != c["slug"]][:6]
    aceeasi_tara = [x for x in CO if x["country"] == c["country"] and x["slug"] != c["slug"]][:6]
    vecini = ""
    if aceeasi_cat:
        vecini += f'<section class="bloc"><h2>More in {e(CATS[c["category"]])}</h2>{lista_fise(aceeasi_cat)}</section>'
    if aceeasi_tara:
        vecini += f'<section class="bloc"><h2>More from {e(tara(c["country"]))}</h2>{lista_fise(aceeasi_tara)}</section>'
    nr = CO.index(c) + 1
    corp = f'''<article class="w pagina-co">
  {fir}
  <header class="co-cap">
    <p class="supra">{e(CATS[c["category"]])} · No. {nr:03d}</p>
    <h1>{e(c["name"])}</h1>
    <p class="lead">{e(c["description"])}</p>
    <p><a class="buton" href="{e(c["url"])}" rel="noopener">Visit {e(c["name"])} <svg class="sageata" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 11 11 5M6 5h5v5"/></svg></a></p>
  </header>
  <div class="co-grila">
    <dl class="fapte">{dl}</dl>
    <div>
      <section class="bloc"><h2>What it makes</h2><ul class="etichete">{prod}</ul></section>
      {inl}
      <p class="nota">Added {e(c["added"])}, last checked {e(c["checked"])}. Something wrong or out of date? <a href="/suggest.html?fix={c["slug"]}#form">Suggest a correction</a>.</p>
    </div>
  </div>
  {vecini}
</article>'''
    org = {"@context": "https://schema.org", "@type": "Organization", "name": c["name"], "url": c["url"], "description": c["description"],
           "address": {"@type": "PostalAddress", "addressCountry": c["country"], **({"addressLocality": c["city"]} if c["city"] else {})}}
    if c["founded"]:
        org["foundingDate"] = str(c["founded"])
    if c["owner"]:
        org["parentOrganization"] = {"@type": "Organization", "name": c["owner"]["name"]}
    desc = f'{c["name"]} ({tara(c["country"])}): {c["description"]}'
    if len(desc) > 160:
        desc = desc[:157].rsplit(" ", 1)[0] + "…"
    pagina(f'company/{c["slug"]}.html', f'{c["name"]}: {CATS[c["category"]]} from {tara(c["country"])} · {NAME}', desc, corp, "", [org, ld_fir])


def categorie(k, v):
    lista = [c for c in CO if c["category"] == k]
    fir, ld_fir = bc((v, None))
    tari = sorted({c["country"] for c in lista}, key=tara)
    corp = f'''<div class="w">
  {fir}
  <header class="pagina-cap"><p class="supra">Category</p><h1>{e(v)}</h1>
  <p class="lead">{len(lista)} {"company or project" if len(lista) == 1 else "companies and projects"} from {len(tari)} {"country" if len(tari) == 1 else "countries"}: {e(", ".join(tara(t) for t in tari))}.</p></header>
  <h2 class="ascuns">All entries</h2>
  {lista_fise(lista)}
</div>'''
    pagina(f"category/{k}.html", f"{v}: European companies and projects · {NAME}",
           f"{len(lista)} European {v.lower()} companies and projects, with their country, licence and the services they replace.", corp, "", [ld_fir])


def tara_pag(cod):
    lista = [c for c in CO if c["country"] == cod]
    fir, ld_fir = bc(("Countries", "/countries.html"), (tara(cod), None))
    cats = sorted({c["category"] for c in lista}, key=lambda k: CATS[k])
    corp = f'''<div class="w">
  {fir}
  <header class="pagina-cap pagina-cap-harta">
    <div><p class="supra">Country</p><h1><span class="steag" aria-hidden="true">{steag(cod)}</span> {e(tara(cod))}</h1>
    <p class="lead">{len(lista)} technology {"company or project" if len(lista) == 1 else "companies and projects"} from {e(tara(cod))}, in {e(", ".join(CATS[k].lower() for k in cats))}.</p></div>
    <div class="harta-mica">{harta(numar_pe_tari(CO), activ=cod)}</div>
  </header>
  <h2 class="ascuns">All entries</h2>
  {lista_fise(lista)}
</div>'''
    pagina(f"country/{cod.lower()}.html", f"Technology companies from {tara(cod)} · {NAME}",
           f"{len(lista)} technology companies and projects from {tara(cod)}: what they make, whether they are open source and what they replace.", corp, "countries", [ld_fir])


def tari_pag():
    nt = numar_pe_tari(CO)
    fir, ld_fir = bc(("Countries", None))
    rows = "".join(f'<li><a href="/country/{k.lower()}.html"><span class="steag" aria-hidden="true">{steag(k)}</span> {e(tara(k))} <span class="cat-n">{n}</span></a></li>'
                   for k, n in sorted(nt.items(), key=lambda kv: (-kv[1], tara(kv[0]))))
    fara = ", ".join(v[0] for k, v in sorted(TARI.items(), key=lambda kv: kv[1][0]) if k not in nt)
    corp = f'''<div class="w">
  {fir}
  <header class="pagina-cap"><p class="supra">Countries</p><h1>Where European tech comes from</h1>
  <p class="lead">{len(CO)} entries from {len(nt)} countries. The atlas counts a company where it was founded or where its main legal entity is, not where its servers or factories are.</p></header>
  <div class="tari-grila"><div class="harta-mare">{harta(nt)}</div><ul class="tari-lista">{rows}</ul></div>
  <p class="nota">No entries yet from: {e(fara)}. <a href="/suggest.html">Suggest one</a>.</p>
</div>'''
    pagina("countries.html", f"European technology by country · {NAME}",
           f"Technology companies and projects from {len(nt)} European countries, on a map of Europe.", corp, "countries", [ld_fir])


def slug(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def alternative():
    inl = {}
    for c in CO:
        for r in c["replaces"]:
            inl.setdefault(r, []).append(c)
    fir, ld_fir = bc(("Alternatives", None))
    index = "".join(f'<li><a href="#{slug(r)}">{e(r)}</a></li>' for r in sorted(inl, key=str.lower))
    blocuri = "".join(
        f'<section class="alt" id="{slug(r)}"><h2>Instead of {e(r)}</h2><ul class="alt-lista">'
        + "".join(f'<li><a href="/company/{c["slug"]}.html">{e(c["name"])}</a> <span>{steag(c["country"])} {e(tara(c["country"]))}'
                  f'{" · open source" if c["open_source"] == "yes" else ""}{" · self-hostable" if c["self_hostable"] else ""}</span></li>' for c in v)
        + "</ul></section>" for r, v in sorted(inl.items(), key=lambda kv: kv[0].lower()))
    corp = f'''<div class="w">
  {fir}
  <header class="pagina-cap"><p class="supra">Alternatives</p><h1>European alternatives to the big services</h1>
  <p class="lead">Pick the service you use today and see what Europe makes instead. {len(inl)} services, from Gmail to AWS.</p></header>
  <ul class="alt-index">{index}</ul>
  <div class="alt-grila">{blocuri}</div>
</div>'''
    pagina("alternatives.html", f"European alternatives to Gmail, Google Drive, AWS and more · {NAME}",
           f"European alternatives to {len(inl)} popular services, from Gmail and Google Drive to AWS, WhatsApp and Google Maps.", corp, "alternatives", [ld_fir])


def despre():
    fir, ld_fir = bc(("About", None))
    corp = f'''<div class="w ingust">
  {fir}
  <header class="pagina-cap"><p class="supra">About</p><h1>About {NAME}</h1>
  <p class="lead">An open atlas of technology made in Europe: hardware, software, online services, cloud providers, open-source projects and the companies behind them.</p></header>
  <div class="proza">
  <h2>The name</h2>
  <p>In 1570, in Antwerp, Abraham Ortelius published the <em>Theatrum Orbis Terrarum</em>, the first modern atlas: the known world, gathered in one book. {NAME} does the same for European technology.</p>
  <h2>What gets in</h2>
  <ul>
    <li>A company or project is listed if it was founded in Europe or if its main legal entity is in Europe, in the EU or not.</li>
    <li>Hardware is listed when the company sells it under its own brand, wherever it is manufactured.</li>
    <li>Software is listed when it is made in Europe.</li>
    <li>Online services, cloud and other software as a service are listed when the company that runs them is European, wherever its servers are.</li>
    <li>Shops that resell other companies' brands are not listed.</li>
    <li>Open-source projects are listed when the foundation, association or company that runs them is in Europe, or, for community projects without one, when they were started in Europe.</li>
    <li>When a company is owned by a group from outside Europe, its page says so, with the owner and its country.</li>
    <li>Companies that have closed, or that have been absorbed into a company outside Europe and lost their own name, are taken out.</li>
  </ul>
  <h2>What the labels mean</h2>
  <ul>
    <li><strong>Open source</strong>: all of the code is published under a free licence. <strong>Partly open</strong>: the apps are open, the service or parts of it are not.</li>
    <li><strong>Self-hostable</strong>: you can run it on your own server.</li>
    <li><strong>Instead of</strong>: the well-known services it can replace.</li>
  </ul>
  <h2 id="contribute">Suggest a company or a correction</h2>
  <p>Use the <a href="/suggest.html">suggestion page</a>: a form on this site, an issue or a pull request on <a href="{REPO_GITHUB}">GitHub</a>, or an email to <a href="mailto:{EMAIL}">{EMAIL}</a>. Every suggestion is checked before it is added.</p>
  <h2>The data</h2>
  <p>Everything in the atlas is available as <a href="/companies.json">JSON</a> and <a href="/companies.csv">CSV</a>, under the <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a> licence: you can reuse it for non-commercial purposes, as long as you credit {NAME} and share your changes under the same licence. New entries also arrive in the <a href="/feed.xml">RSS feed</a>.</p>
  <h2>Privacy</h2>
  <p>This website uses no cookies, has no statistics and loads nothing from other servers. The server only keeps the usual access logs, for security. The light or dark choice is remembered in your own browser. The details, including what happens to a suggestion you send, are in the <a href="/privacy.html">privacy policy</a>.</p>
  <h2>Who makes it</h2>
  <p>{NAME} is a <a href="https://thinkopen.ro/">ThinkOpen</a> project. It started in 2025 as EuroTech Atlas.</p>
  </div>
</div>'''
    pagina("about.html", f"About · {NAME}", f"What {NAME} is, which companies get in, what the labels mean and how to suggest a company.", corp, "about", [ld_fir])


def confidentialitate():
    fir, ld_fir = bc(("Privacy", None))
    corp = f'''<div class="w ingust">
  {fir}
  <header class="pagina-cap"><p class="supra">Privacy</p><h1>Privacy policy</h1>
  <p class="lead">You can read the whole atlas without giving any personal data. Apart from the usual server logs, we only get what you write yourself, in the suggestion form or in an email.</p></header>
  <div class="proza">
  <h2>Who looks after your data</h2>
  <p>The data controller is Moldovan Cristian, the person who makes and runs ThinkOpen, the home of {NAME}. There is no company behind the website. For any question about your data, write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <h2>What data is collected and why</h2>
  <p>{NAME} has no accounts, no statistics and no advertising. Data reaches us in three ways, always on the basis of legitimate interest (Art. 6(1)(f) GDPR):</p>
  <ul>
    <li><strong>Server logs.</strong> Like any website, the server records the IP address, the page requested, the time and the browser for each visit. They are used only for security and to fix problems.</li>
    <li><strong>The suggestion form.</strong> What you write about a company is saved on the server and sent to our mailbox, so that it can be checked and added. Your email address is optional and is used only to answer you. Your IP address is not saved with the suggestion. To limit suggestions to five per hour, the server keeps a scrambled fingerprint of it, which is deleted the next time the form is used after that hour.</li>
    <li><strong>Emails.</strong> If you write to us, your address, your name and your message are used only to reply to you.</li>
  </ul>
  <h2>What becomes public</h2>
  <p>Only the facts about the company, after they are checked. Your name and your email address are never published. Issues and pull requests on GitHub are public from the start and follow <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub's privacy statement</a>.</p>
  <h2>How long it is kept</h2>
  <p>The hosting provider keeps the server logs for the period it sets, after which they are deleted automatically. Suggestions and emails are kept for as long as they are needed to check the entry and to answer you. On request, they are deleted sooner.</p>
  <h2>Who else can see the data</h2>
  <p>The data is not sold and not given to anyone for advertising. Only the hosting company, Hosterion, whose servers in the European Union hold the website and the mailbox, can see it. The website loads nothing from other servers.</p>
  <h2>Cookies</h2>
  <p>{NAME} uses no cookies. If you choose the light or the dark theme, the choice is remembered only in your browser and you can delete it from the browser settings.</p>
  <h2>Your rights</h2>
  <p>Under Regulation (EU) 2016/679 (GDPR), you have the right to know what data exists about you, to correct it, to have it erased, to restrict its use, to receive it in a format you can pass on and to object to its processing. Write to <a href="mailto:{EMAIL}">{EMAIL}</a>; you will get an answer within one month. If you are not satisfied, you can complain to the Romanian data protection authority (ANSPDCP), <a href="https://www.dataprotection.ro/">www.dataprotection.ro</a>, or to the authority in your country.</p>
  <p>Last updated: December 2026.</p>
  </div>
</div>'''
    pagina("privacy.html", f"Privacy · {NAME}", f"What data {NAME} collects, why, how long it is kept and what rights you have.", corp, "privacy", [ld_fir])


def propune():
    """Pagina prin care vizitatorii propun o companie nouă sau o corectură: formularul de pe site (submit.php),
    un issue pe GitHub, un pull request sau un e-mail."""
    fir, ld_fir = bc(("Suggest a company", None))
    opt_tara = "".join(f'<option value="{k}">{e(v[0])}</option>' for k, v in sorted(TARI.items(), key=lambda kv: kv[1][0]))
    opt_cat = "".join(f'<option value="{k}">{e(v)}</option>' for k, v in sorted(CATS.items(), key=lambda kv: kv[1]))
    opt_co = "".join(f'<option value="{c["slug"]}">{e(c["name"])}</option>' for c in CO)
    gh_nou = f"{REPO_GITHUB}/issues/new?template=new-company.yml"
    gh_fix = f"{REPO_GITHUB}/issues/new?template=correction.yml"
    from urllib.parse import quote
    corp_mail = ("Company name:\nWebsite:\nCountry and city:\nYear founded:\nWhat it makes:\n"
                 "Open source (yes / partly / no) and licence:\nCan it be self-hosted:\nWhich services it can replace:\nSource for the details:\n")
    mail = f"mailto:{EMAIL}?subject={quote('Theatrum Tech: new company')}&body={quote(corp_mail)}"
    corp = f"""<div class="w">
  {fir}
  <header class="pagina-cap"><p class="supra">Contribute</p><h1>Suggest a company</h1>
  <p class="lead">Know a European technology company or project that is missing, or something here that is wrong or out of date? Choose the way that suits you; every suggestion is checked before it goes into the atlas.</p></header>
  <ul class="cai">
    <li><a href="#form"><span class="cai-n">1</span><strong>The form on this page</strong><span>No account needed. The quickest way.</span></a></li>
    <li><a href="{gh_nou}" rel="noopener"><span class="cai-n">2</span><strong>An issue on GitHub</strong><span>A ready-made form; you can follow the discussion.</span></a></li>
    <li><a href="{REPO_GITHUB}/blob/main/README.md#adding-or-correcting-an-entry" rel="noopener"><span class="cai-n">3</span><strong>A pull request</strong><span>Add the entry to data/companies.json yourself.</span></a></li>
    <li><a href="{e(mail)}"><span class="cai-n">4</span><strong>An email</strong><span>To {EMAIL}, with a template to fill in.</span></a></li>
  </ul>

  <section class="formular" id="form">
    <h2>The form</h2>
    <p class="mesaj" id="mesaj" role="status" hidden></p>
    <form method="post" action="/submit.php" id="propune">
      <fieldset class="fel"><legend>What would you like to do?</legend>
        <label><input type="radio" name="kind" value="new" checked> Suggest a new company or project</label>
        <label><input type="radio" name="kind" value="fix"> Correct an entry</label>
      </fieldset>
      <div class="grila-f">
        <label class="doar-fix" hidden><span>Which entry? *</span><select name="fix_slug"><option value="">Choose…</option>{opt_co}</select></label>
        <label><span>Name *</span><input name="name" maxlength="100" required autocomplete="off"></label>
        <label class="doar-nou"><span>Website *</span><input name="url" type="url" maxlength="300" placeholder="https://" required></label>
        <label class="doar-nou"><span>Country *</span><select name="country" required><option value="">Choose…</option>{opt_tara}</select></label>
        <label class="doar-nou"><span>City</span><input name="city" maxlength="80"></label>
        <label class="doar-nou"><span>Year founded</span><input name="founded" inputmode="numeric" pattern="[0-9]{{4}}" maxlength="4"></label>
        <label class="doar-nou"><span>Category</span><select name="category"><option value="">Not sure</option>{opt_cat}</select></label>
        <label class="doar-nou lat"><span>What it makes</span><textarea name="description" rows="3" maxlength="600"></textarea></label>
        <label class="doar-nou"><span>Open source?</span><select name="open_source"><option value="">Not sure</option><option value="yes">Yes, all of it</option><option value="partly">Partly (the apps)</option><option value="no">No</option></select></label>
        <label class="doar-nou"><span>Can it be self-hosted?</span><select name="self_hostable"><option value="">Not sure</option><option value="yes">Yes</option><option value="no">No</option></select></label>
        <label class="doar-nou lat"><span>Which services can it replace?</span><input name="replaces" maxlength="300" placeholder="Gmail, Google Drive…"></label>
        <label class="lat"><span class="doar-nou">Anything else</span><span class="doar-fix" hidden>What is wrong, and what is right? *</span><textarea name="note" rows="4" maxlength="2000"></textarea></label>
        <label class="lat"><span>Source</span><input name="source" maxlength="300" placeholder="A link that confirms the details"></label>
        <label class="lat"><span>Your email, if you want an answer (<a href="/privacy.html">privacy</a>)</span><input name="contact" type="email" maxlength="120" autocomplete="email"></label>
        <label class="capcana" aria-hidden="true"><span>Leave this empty</span><input name="website" tabindex="-1" autocomplete="off"></label>
        <input type="hidden" name="token" value="">
      </div>
      <p class="trimite"><button class="buton" type="submit">Send the suggestion</button>
      <small>Only what you write here is kept, to check and add the entry. Your email is optional and used only to answer you. No cookies.</small></p>
      <noscript><p class="nota">The form needs JavaScript (a small check against spam). Without it, use GitHub or email.</p></noscript>
    </form>
  </section>
</div>"""
    pagina("suggest.html", f"Suggest a company · {NAME}", f"Suggest a European technology company for {NAME}, or a correction: through a form, GitHub or email.", corp, "suggest", [ld_fir])


def eroare():
    corp = '''<div class="w ingust pierdut">
  <p class="supra">404</p>
  <h1>Not on the map</h1>
  <p class="lead">This page does not exist, or it has moved.</p>
  <p><a class="buton" href="/">Back to the atlas</a></p>
</div>'''
    pagina("404.html", f"Page not found · {NAME}", "This page does not exist.", corp, "", None, robots="noindex")


# ------------------------------------------------------------------ date, flux, hartă, server

def exporturi():
    out = [{k: v for k, v in c.items()} | {"country_name": tara(c["country"]), "category_name": CATS[c["category"]],
                                           "page": f'{SITE}/company/{c["slug"]}.html'} for c in CO]
    scrie("companies.json", json.dumps({"name": NAME, "url": SITE + "/", "license": "CC BY-NC-SA 4.0", "updated": AZI,
                                         "count": len(out), "companies": out}, ensure_ascii=False, indent=2) + "\n")
    buf = io.StringIO()
    w = csv.writer(buf)
    campuri = ["slug", "name", "url", "country", "country_name", "city", "founded", "category", "category_name", "description",
               "products", "open_source", "license", "self_hostable", "replaces", "owner", "owner_country", "added", "checked"]
    w.writerow(campuri)
    for c in CO:
        w.writerow([c["slug"], c["name"], c["url"], c["country"], tara(c["country"]), c["city"], c["founded"] or "", c["category"],
                    CATS[c["category"]], c["description"], "; ".join(c["products"]), c["open_source"], c["license"],
                    "yes" if c["self_hostable"] else "no", "; ".join(c["replaces"]), (c["owner"] or {}).get("name", ""),
                    (c["owner"] or {}).get("country", ""), c["added"], c["checked"]])
    scrie("companies.csv", buf.getvalue())

    noi = sorted(CO, key=lambda c: (c["added"], c["name"]), reverse=True)[:40]
    items = "".join(f'''
  <entry>
    <title>{e(c["name"])} ({e(tara(c["country"]))})</title>
    <link href="{SITE}/company/{c["slug"]}.html"/>
    <id>{SITE}/company/{c["slug"]}.html</id>
    <updated>{c["added"]}T12:00:00Z</updated>
    <category term="{e(CATS[c["category"]])}"/>
    <summary>{e(c["description"])}</summary>
  </entry>''' for c in noi)
    scrie("feed.xml", f'''<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en">
  <title>{NAME}: new entries</title>
  <subtitle>{TAGLINE}</subtitle>
  <link href="{SITE}/"/>
  <link rel="self" href="{SITE}/feed.xml"/>
  <id>{SITE}/</id>
  <updated>{noi[0]["added"] if noi else AZI}T12:00:00Z</updated>
  <author><name>ThinkOpen</name></author>{items}
</feed>
''')


def harta_site(pagini):
    urls = "".join(f"\n  <url><loc>{SITE}/{'' if p == 'index.html' else p}</loc><lastmod>{ultima_schimbare(p)}</lastmod></url>" for p in pagini)
    scrie("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}\n</urlset>\n')
    scrie("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    scrie(".htaccess", r"""# Theatrum Tech: fișiere statice. Fișier făcut de tools/build.py.
ErrorDocument 404 /404.html
Options -Indexes
AddDefaultCharset utf-8
AddType font/woff2 .woff2
AddType application/atom+xml .xml
AddType text/csv .csv

# HTTPS și fără „www.”
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{HTTPS} off [OR]
  RewriteCond %{HTTP_HOST} ^www\. [NC]
  RewriteRule ^ https://theatrum.thinkopen.ro%{REQUEST_URI} [L,R=301]
</IfModule>

<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css text/csv application/javascript application/json application/atom+xml application/xml image/svg+xml
</IfModule>

<IfModule mod_headers.c>
  Header always set Strict-Transport-Security "max-age=31536000"
  Header set X-Content-Type-Options "nosniff"
  Header set X-Frame-Options "DENY"
  Header set Referrer-Policy "strict-origin-when-cross-origin"
  Header set Permissions-Policy "camera=(), microphone=(), geolocation=()"
  Header set Content-Security-Policy "default-src 'self'; img-src 'self' data:; script-src 'self'; style-src 'self'; font-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
  # stilul și scripturile au amprenta în adresă (?v=…), deci pot sta un an în browser
  <FilesMatch "\.(css|js|woff2)$">
    Header set Cache-Control "public, max-age=31536000, immutable"
  </FilesMatch>
  <FilesMatch "\.(png|svg|jpg|webp|ico)$">
    Header set Cache-Control "public, max-age=604800"
  </FilesMatch>
  <FilesMatch "\.(json|csv)$">
    Header set Access-Control-Allow-Origin "*"
  </FilesMatch>
</IfModule>

# uneltele și datele de lucru nu sunt pentru vizitatori
<FilesMatch "(?i)(\.(py|md|sh)$|^README|^LICENSE|^smtp|^CHANGELOG|^error_log)">
  Require all denied
</FilesMatch>
RedirectMatch 403 ^/(tools|data|sugestii)(/|$)
RedirectMatch 403 /\.(?!well-known)
""")


def main():
    pagini = ["index.html", "alternatives.html", "countries.html", "about.html", "suggest.html", "privacy.html"]
    propune()
    prima()
    alternative()
    tari_pag()
    despre()
    confidentialitate()
    eroare()
    for c in CO:
        companie(c)
        pagini.append(f'company/{c["slug"]}.html')
    for k, v in CATS.items():
        categorie(k, v)
        pagini.append(f"category/{k}.html")
    for cod in sorted(numar_pe_tari(CO)):
        tara_pag(cod)
        pagini.append(f"country/{cod.lower()}.html")
    exporturi()
    harta_site(pagini)
    print(f"Gata: {len(pagini)} pagini, {len(CO)} intrări.")


main()
