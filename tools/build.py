#!/usr/bin/env python3
"""Builds peekaboo.rishinkalra.com into docs/ (served by GitHub Pages).

  python3 tools/build.py

Each page lives in content/ as an HTML fragment that starts with a JSON block:

  <!--meta
  {"title": "...", "description": "...", "kind": "guide", ...}
  -->
  <p>Body…</p>

content/index.html becomes /, content/help.html becomes /help/, and
content/guides/<slug>.html becomes /guides/<slug>/. This script adds the head
(title, description, canonical, social cards, structured data), the top bar,
the footer, and writes sitemap.xml and robots.txt.
"""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT, STATIC, OUT = ROOT / "content", ROOT / "static", ROOT / "docs"
SITE = "https://peekaboo.rishinkalra.com"
DOMAIN = "peekaboo.rishinkalra.com"
APP_ID = "6830554226"
APP_NAME = "Peekaboo: Baby Play"


def store_url(ct):
    """App Store link that shows up as a campaign in App Store Connect."""
    return f"https://apps.apple.com/app/apple-store/id{APP_ID}?pt=129732472&ct={ct}&mt=8"


APPLE_SVG = ('<svg viewBox="0 0 384 512" aria-hidden="true"><path fill="currentColor" d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8'
             '-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 '
             '14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6'
             '-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 '
             '44.3-25.4 71.9 26.1 2 49.9-11.4 69.3-34.3z"/></svg>')


def store_button(ct):
    return (f'<a class="store-btn" href="{store_url(ct)}">{APPLE_SVG}'
            '<span><small>Download on the</small>App Store</span></a>')


AUTHOR = {"@type": "Person", "name": "Rishin Kalra", "url": "https://rishinkalra.com/about.html"}
APP_LD = {
    "@type": "MobileApplication",
    "@id": f"{SITE}/#app",
    "name": APP_NAME,
    "alternateName": "Peekaboo",
    "description": "A calm first app for babies and toddlers from about 12 months: tap a window and an animal, "
                   "or someone from your own family, pops out to say peekaboo in their own voice.",
    "operatingSystem": "iOS, iPadOS",
    "applicationCategory": "EducationalApplication",
    "contentRating": "4+",
    "audience": {"@type": "PeopleAudience", "suggestedMinAge": 1, "suggestedMaxAge": 4},
    "url": f"{SITE}/",
    "downloadUrl": f"https://apps.apple.com/app/id{APP_ID}",
    "installUrl": f"https://apps.apple.com/app/id{APP_ID}",
    "image": f"{SITE}/img/icon.png",
    "screenshot": [f"{SITE}/img/screen-{i}.jpg" for i in range(1, 7)],
    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    "author": AUTHOR,
}


def read_page(path):
    text = path.read_text()
    m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->\s*", text, re.S)
    if not m:
        raise SystemExit(f"{path}: missing <!--meta {{...}} --> block")
    meta = json.loads(m.group(1))
    meta["body"] = text[m.end():]
    rel = path.relative_to(CONTENT).with_suffix("")
    if rel.name == "index":
        meta["url"] = "/" + (str(rel.parent) + "/" if str(rel.parent) != "." else "")
    elif rel.name == "404":
        meta["url"] = "/404.html"
    else:
        meta["url"] = f"/{rel}/"
    meta["out"] = OUT / ("404.html" if rel.name == "404" else meta["url"].strip("/") + "/index.html" if meta["url"] != "/" else "index.html")
    return meta


def e(s):
    return html.escape(s, quote=True)


def head(p):
    url = SITE + p["url"]
    image = SITE + p.get("image", "/img/og.jpg")
    ld = []
    if p["kind"] == "home":
        ld.append(APP_LD)
        ld.append({"@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/", "name": "Peekaboo", "publisher": AUTHOR})
    if p["kind"] == "guide":
        ld.append({
            "@type": "Article", "headline": p["h1"], "description": p["description"],
            "datePublished": p["published"], "dateModified": p.get("updated", p["published"]),
            "author": AUTHOR, "publisher": AUTHOR, "image": image, "mainEntityOfPage": url,
            "about": {"@id": f"{SITE}/#app"} if p.get("about_app") else None,
        })
        ld[-1] = {k: v for k, v in ld[-1].items() if v is not None}
    if p.get("faq"):
        ld.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
            for q, a in p["faq"]]})
    if p.get("howto"):
        ld.append({"@type": "HowTo", "name": p["howto"]["name"], "step": [
            {"@type": "HowToStep", "position": i + 1, "text": s} for i, s in enumerate(p["howto"]["steps"])]})
    if p["kind"] in ("guide", "page", "list"):
        crumbs = [("Peekaboo", "/")]
        if p["kind"] == "guide":
            crumbs.append(("Guides", "/guides/"))
        crumbs.append((p.get("crumb", p["h1"]), p["url"]))
        ld.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]})
    graph = json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False) if ld else ""
    robots = "noindex" if p["kind"] == "404" else "index, follow, max-image-preview:large"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["description"])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta name="theme-color" content="#7fc6ef">
<meta property="og:type" content="{'article' if p['kind'] == 'guide' else 'website'}">
<meta property="og:site_name" content="Peekaboo">
<meta property="og:title" content="{e(p.get("og_title", p["title"]))}">
<meta property="og:description" content="{e(p["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="48x48" href="/img/favicon-48.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">
{f'<script type="application/ld+json">{graph}</script>' if graph else ''}
</head>"""


def bar(p):
    solid = "" if p["kind"] == "home" else " solid"
    cur = lambda u: ' aria-current="page"' if p["url"].startswith(u) else ""
    return f"""<header class="bar{solid}">
  <a class="brand" href="/"><img src="/img/icon.png" alt="" width="36" height="36"><span>Peekaboo</span></a>
  <nav aria-label="Main">
    <a href="/guides/"{cur('/guides/')}>Guides</a>
    <a href="/help/"{cur('/help/')}>Help</a>
    <a class="get" href="{store_url('web-nav')}">{APPLE_SVG}Get the app</a>
  </nav>
</header>"""


FOOT = f"""<footer class="foot">
  <div class="wrap foot-inner">
    <div>
      <strong class="round" style="font-size:1.15rem;color:#fff">Peekaboo: Baby Play</strong>
      <p class="small">A calm first app for little ones. No ads, no purchases, no data collected.</p>
      <p class="small">Made by <a href="https://rishinkalra.com/">Rishin Kalra</a> for his daughter, Divi.</p>
    </div>
    <ul aria-label="More">
      <li><a href="{store_url('web-footer')}">App Store</a></li>
      <li><a href="/guides/">Guides for parents</a></li>
      <li><a href="/help/">Help</a></li>
      <li><a href="/privacy/">Privacy</a></li>
    </ul>
  </div>
</footer>"""


def cta_box(ct):
    return f"""<div class="cta-box">
  <img src="/img/icon.png" alt="" width="64" height="64">
  <div><strong>Peekaboo: Baby Play</strong>
  <p>Tap a window and an animal, or someone from your own family, pops out to say “Peekaboo!” Free, no ads, nothing collected.</p></div>
  {store_button(ct)}
  <img class="cta-shot" src="/img/screen-2.jpg" width="600" height="1304" loading="lazy" alt="Family photos peeking out of the windows in Peekaboo">
</div>"""


def page_head(p):
    crumbs = '<a href="/">Peekaboo</a>'
    if p["kind"] == "guide":
        crumbs += ' / <a href="/guides/">Guides</a>'
    dek = f'<p class="dek">{p["dek"]}</p>' if p.get("dek") else ""
    meta = ""
    if p["kind"] == "guide":
        meta = f'<p class="meta">By Rishin Kalra · Updated {human_date(p.get("updated", p["published"]))}</p>'
    return f"""<div class="page-head"><div class="wrap">
  <p class="crumbs">{crumbs}</p>
  <h1>{p["h1"]}</h1>
  {dek}{meta}
</div></div>"""


def human_date(iso):
    y, m, d = iso.split("-")
    months = "January February March April May June July August September October November December".split()
    return f"{int(d)} {months[int(m) - 1]} {y}"


def guide_cards(guides, exclude=None, ct=None):
    items = []
    for g in guides:
        if g["url"] == exclude:
            continue
        items.append(f'<li><a class="card" href="{g["url"]}"><span class="ico" aria-hidden="true">{g["icon"]}</span>'
                     f'<h3>{g["h1"]}</h3><p>{g["card"]}</p></a></li>')
    return '<ul class="cards">' + "".join(items) + "</ul>"


def reviews_section():
    """Real parent reviews from content/reviews.json. Shows nothing until there is at least one.

    Only quotes from real parents who agreed to be quoted, word for word (light trims marked with …).
    """
    f = CONTENT / "reviews.json"
    items = json.loads(f.read_text()) if f.exists() else []
    if not items:
        return ""
    cards = "".join(
        f'<li><figure class="review"><div class="stars" aria-label="{r.get("stars", 5)} out of 5 stars">{"★" * r.get("stars", 5)}</div>'
        f'<blockquote>“{e(r["quote"])}”</blockquote><figcaption>{e(r["name"])}{", " + e(r["detail"]) if r.get("detail") else ""}</figcaption></figure></li>'
        for r in items)
    return (f'<section class="sec reviews" aria-labelledby="reviews-title"><div class="wrap">'
            f'<p class="eyebrow">From parents</p><h2 class="h2" id="reviews-title">What parents say</h2>'
            f'<ul class="review-grid">{cards}</ul></div></section>')


def render(p, guides):
    body = p["body"]
    body = body.replace("{{GUIDE_CARDS}}", guide_cards(guides))
    body = body.replace("{{REVIEWS}}", reviews_section())
    body = re.sub(r"\{\{STORE:([\w-]+)\}\}", lambda m: store_button(m.group(1)), body)
    if p.get("faq"):
        faq_html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in p["faq"])
        body = body.replace("{{FAQ}}", faq_html)
    if p["kind"] == "home":
        main = body
    else:
        extra = ""
        if p["kind"] == "guide":
            extra = cta_box("web-guide")
        more = ""
        if p["kind"] == "guide":
            more = f'<section class="more" aria-label="More guides"><h2>More for parents</h2>{guide_cards(guides, exclude=p["url"])}</section>'
        if extra and '<section class="sources"' in body:
            i = body.index('<section class="sources"')
            body, extra = body[:i] + extra + body[i:], ""
        main = f'{page_head(p)}<article class="article">{body}{extra}</article>{more}'
    js = '<script src="/site.js" defer></script>' if p["kind"] == "home" else ""
    return f"""{head(p)}
<body>
<a class="skip" href="#main">Skip to content</a>
{bar(p)}
<main id="main">
{main}
</main>
{FOOT}
{js}
</body>
</html>
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT)
    pages = [read_page(f) for f in sorted(CONTENT.rglob("*.html"))]
    guides = sorted([p for p in pages if p["kind"] == "guide"], key=lambda g: g.get("order", 99))
    for p in pages:
        p["out"].parent.mkdir(parents=True, exist_ok=True)
        p["out"].write_text(render(p, guides))
    (OUT / "CNAME").write_text(DOMAIN + "\n")
    (OUT / ".nojekyll").write_text("")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    urls = "".join(
        f"  <url><loc>{SITE}{p['url']}</loc><lastmod>{p.get('updated', p.get('published', '2026-12-12'))}</lastmod></url>\n"
        for p in pages if p["kind"] != "404")
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    for p in pages:
        print(f"{p['url']:52} {len(p['title']):3} title  {len(p['description']):3} desc")


if __name__ == "__main__":
    main()
