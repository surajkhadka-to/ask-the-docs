"""Step 1 of Ask the Docs: collect canada.ca pages for the corpus.

For each topic it fetches the hub page plus every subpage the hub links to
under the topic's path (and the matching FCAC "rights" page), extracts the
<main> content, and saves it as Markdown with source metadata.

Usage:  python scripts/fetch_canada.py            (writes to Docs/web/)
"""
import json
import re
import time
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urldefrag

from lxml import html

BASE = "https://www.canada.ca"
OUT = Path(__file__).resolve().parent.parent / "Docs" / "web"
UA = "Mozilla/5.0 (compatible; ask-the-docs-fetcher/1.0)"

TOPICS = {
    "tfsa": "/en/revenue-agency/services/tax/individuals/topics/tax-free-savings-account",
    "fhsa": "/en/revenue-agency/services/tax/individuals/topics/first-home-savings-account",
    "credit-cards": "/en/financial-consumer-agency/services/credit-cards",
    "mortgages": "/en/financial-consumer-agency/services/mortgages",
}
EXTRA = {
    "credit-cards": ["/en/financial-consumer-agency/services/rights-responsibilities/rights-credit-cards.html"],
    "mortgages": ["/en/financial-consumer-agency/services/rights-responsibilities/rights-mortgages.html"],
}
# Pages that are tools/stats rather than explanatory text
SKIP = {"fhsa-statistics.html", "fhsa-estimators.html", "infographic-home-equity-credit.html"}

DROP_XPATH = (
    "//script|//style|//noscript|//nav|//aside|//form|//button"
    "|//*[contains(@class,'pagedetails')]|//*[contains(@class,'gc-pg-hlpfl')]"
    "|//*[contains(@class,'wb-inv')]|//*[@id='wb-dtmd']"
)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def text_of(el) -> str:
    return re.sub(r"\s+", " ", el.text_content()).strip()


def to_markdown(main) -> str:
    lines = []
    for el in main.iter("h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "tr", "dt", "dd", "div"):
        is_mg_row = el.tag == "div" and "mg-row" in (el.get("class") or "")
        if el.tag == "div" and not is_mg_row:
            continue
        # skip elements nested inside another collected block (e.g. p inside li)
        if any(a.tag in ("li", "tr", "dd") for a in el.iterancestors()) and el.tag in ("p", "li"):
            if el.tag == "p" or el.getparent().tag not in ("ul", "ol"):
                continue
        t = text_of(el)
        if not t:
            continue
        if is_mg_row:  # canada.ca "math grid" row: operator, amount, label
            cells = [text_of(c) for c in el if c.tag == "div"]
            lines.append("    " + "  ".join(c for c in cells if c))
        elif el.tag[0] == "h":
            lines.append("\n" + "#" * int(el.tag[1]) + " " + t + "\n")
        elif el.tag == "li":
            depth = sum(1 for a in el.iterancestors() if a.tag in ("ul", "ol")) - 1
            lines.append("  " * max(depth, 0) + "- " + t)
        elif el.tag == "tr":
            cells = [text_of(c) for c in el if c.tag in ("td", "th")]
            lines.append("| " + " | ".join(cells) + " |")
        else:
            lines.append(t + "\n")
    md = "\n".join(lines)
    # trim boilerplate footer blocks that live inside <main>
    md = re.split(r"\n#+ (?:On social media|From:)\s*\n", md)[0]
    return re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"


def extract(page: str):
    doc = html.fromstring(page)
    main = (doc.xpath("//main[@property='mainContentOfPage']") or doc.xpath("//main") or [doc])[0]
    for bad in main.xpath("|".join("." + part for part in DROP_XPATH.split("|"))):
        bad.getparent().remove(bad)
    h1 = main.xpath(".//h1")
    title = text_of(h1[0]) if h1 else text_of(doc.xpath("//title")[0])
    modified = doc.xpath("//meta[@name='dcterms.modified']/@content")
    return title, to_markdown(main), (modified[0] if modified else "")


MAX_DEPTH = 3  # hub -> subpage -> sub-subpage -> ...


def subpage_links(page: str, prefixes):
    doc = html.fromstring(page)
    found = []
    for href in doc.xpath("//main//a/@href"):
        path = urldefrag(urljoin(BASE, href))[0].replace(BASE, "").replace("/content/canadasite", "")
        if not path.endswith(".html") or path in found:
            continue
        if path.rsplit("/", 1)[-1] in SKIP:
            continue
        if any(path.startswith(p + "/") for p in prefixes):
            found.append(path)
    return found


def slug_for(path: str, prefixes) -> str:
    for p in prefixes:
        if path == p + ".html":
            return "index" if p == prefixes[0] else p.rsplit("/", 1)[-1]
        if path.startswith(p + "/"):
            rel = path[len(p) + 1:].removesuffix(".html").replace("/", "_")
            return rel if p == prefixes[0] else p.rsplit("/", 1)[-1] + "_" + rel
    return path.rsplit("/", 1)[-1].removesuffix(".html")


def main():
    manifest = []
    today = date.today().isoformat()
    for topic, prefix in TOPICS.items():
        folder = OUT / topic
        folder.mkdir(parents=True, exist_ok=True)
        extras = EXTRA.get(topic, [])
        prefixes = [prefix] + [e.removesuffix(".html") for e in extras]
        queue = [(prefix + ".html", 0)] + [(e, 1) for e in extras]
        seen = {p for p, _ in queue}
        while queue:
            path, depth = queue.pop(0)
            url = BASE + path
            try:
                page = fetch(url)
                title, body, modified = extract(page)
            except Exception as e:  # keep going, report at end
                print(f"  FAIL {url}: {e}")
                manifest.append({"topic": topic, "url": url, "error": str(e)})
                continue
            if depth < MAX_DEPTH:
                for link in subpage_links(page, prefixes):
                    if link not in seen:
                        seen.add(link)
                        queue.append((link, depth + 1))
            slug = slug_for(path, prefixes)
            out = folder / f"{slug}.md"
            front = f"---\ntitle: \"{title}\"\nsource: {url}\ntopic: {topic}\npage_modified: {modified}\nfetched: {today}\n---\n\n"
            out.write_text(front + body, encoding="utf-8")
            words = len(body.split())
            manifest.append({"topic": topic, "title": title, "url": url, "file": str(out.relative_to(OUT.parent)), "words": words, "page_modified": modified})
            print(f"  {topic:13} {words:5}w  {out.name}")
            time.sleep(0.5)  # be polite to canada.ca
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    ok = [m for m in manifest if "error" not in m]
    print(f"\nSaved {len(ok)} pages ({sum(m['words'] for m in ok)} words); {len(manifest) - len(ok)} failures.")


if __name__ == "__main__":
    main()
