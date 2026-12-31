#!/usr/bin/env python3
"""Sync WestAsia.ai country-page topic tile counts with topic-page entity rows.

Run from the repo root after expanding any topic page:
    python3 tools/sync_topic_counts.py           # rewrite country pages in place
    python3 tools/sync_topic_counts.py --check   # report mismatches, write nothing

Counting rule: rows of the first entity table on <country>-<topic>.html
(header contains "Name"), excluding the header row and excluding the
"Real verified data" World Bank indicator table. Touristic places are
counted by tp-card. Places of worship use the first (major places) table.
A topic with no entity rows is labelled "Collection in progress" instead
of carrying a count. "Context guide" blurbs (nascent sectors) are kept
as-is. Only the leading count of a blurb and its data-search copy change;
descriptors and highlights are preserved.
"""
import os
import re
import sys

COUNTRIES = [
    "armenia", "azerbaijan", "bahrain", "cyprus", "egypt", "georgia",
    "iran", "iraq", "israel", "jordan", "kuwait", "lebanon", "morocco",
    "oman", "palestine", "qatar", "saudi-arabia", "syria", "turkey",
    "uae", "yemen",
]
TOPICS = [
    "local-heritage", "international-schools", "property", "fine-dining",
    "free-zones", "aesthetics", "health", "old-money", "luxury-services",
    "neighbourhoods", "boutiques", "guidelines", "robotics",
    "embodied-ai", "lab-diamonds", "sovereign-ai", "camel-racing",
    "touristic-places",
]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) \
    if os.path.basename(os.path.dirname(os.path.abspath(__file__))) == "tools" \
    else os.getcwd()

TILE_RE = re.compile(
    r'(?P<pre><a class="tile[^"]*" href="(?P<href>[^"]+)" data-search=")'
    r'(?P<search>[^"]*)'
    r'(?P<mid>".*?<h3>.*?</h3><p>)'
    r'(?P<blurb>.*?)'
    r'(?P<post></p>)',
    re.S,
)
EMPTY_ROW_RE = re.compile(
    r"collection in progress|coming soon|no listings|no entries|"
    r"no verified (entities|entity|listings|places|entries)",
    re.I,
)
CONTEXT_RE = re.compile(r"^context guide\b", re.I)


def _text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def count_entities(html, topic):
    """Entity rows on a topic page; 0 when collection is still empty."""
    if topic == "touristic-places":
        return len(re.findall(r'class="tp-card"', html))
    for table in re.findall(r"<table[^>]*>(.*?)</table>", html, re.S | re.I):
        head = re.search(r"<tr[^>]*>(.*?)</tr>", table, re.S | re.I)
        if not head:
            continue
        header = _text(head.group(1)).lower()
        if "indicator" in header:  # World Bank real-data table
            continue
        if "name" not in header and topic != "places-of-worship":
            continue
        body = re.search(r"<tbody[^>]*>(.*?)</tbody>", table, re.S | re.I)
        rows_html = body.group(1) if body else table[head.end():]
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", rows_html, re.S | re.I)
        rows = [r for r in rows if _text(r)]
        if len(rows) == 1 and EMPTY_ROW_RE.search(_text(rows[0])):
            return 0
        return len(rows)
    return 0


def new_blurb(blurb, count):
    if count == 0:
        if re.match(r"\d+\s", blurb):
            rest = re.sub(r"^\d+\s+[^·]*", "", blurb).lstrip(" ·")
            return "Collection in progress" + (f" · {rest}" if rest else "")
        if CONTEXT_RE.match(blurb) or "in progress" in blurb.lower():
            return blurb
        if blurb.endswith(" guide"):
            return "Collection in progress"
        return f"Collection in progress · {blurb}"
    if re.match(r"\d+\s", blurb):
        return re.sub(r"^\d+", str(count), blurb, count=1)
    if CONTEXT_RE.match(blurb):
        return blurb
    if blurb.endswith(" guide"):
        return f"{count} listed " + ("entity" if count == 1 else "entities")
    if blurb.startswith("Verified places"):
        return f"{count} verified places" + blurb[len("Verified places"):]
    noun = "entity" if count == 1 else "entities"
    return f"{count} listed {noun} · {blurb}"


INTRO_RE = re.compile(r"(\d+)( named [^<]*? places in )")


def sync_intro(country, topic, check=False):
    """Keep a topic page's 'N named ... places in X' intro = entity rows."""
    path = os.path.join(ROOT, f"{country}-{topic}.html")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        html = fh.read()
    count = count_entities(html, topic)
    m = INTRO_RE.search(html)
    if not m or int(m.group(1)) == count:
        return []
    new_html = INTRO_RE.sub(f"{count}\\2", html, count=1)
    assert new_html.count("G-BYF78C2JVQ") == html.count("G-BYF78C2JVQ")
    if not check:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new_html)
    return [(f"{country}-{topic}.html intro", count,
             m.group(0), f"{count}{m.group(2)}")]


def sync_country(country, check=False):
    path = os.path.join(ROOT, f"{country}.html")
    with open(path, encoding="utf-8") as fh:
        html = fh.read()
    changes = []

    def repl(m):
        href = m.group("href")
        topic = href[len(country) + 1:-len(".html")] \
            if href.startswith(country + "-") else None
        if topic not in TOPICS:
            return m.group(0)
        topic_path = os.path.join(ROOT, href)
        if not os.path.exists(topic_path):
            return m.group(0)
        with open(topic_path, encoding="utf-8") as fh:
            count = count_entities(fh.read(), topic)
        blurb, search = m.group("blurb"), m.group("search")
        updated = new_blurb(blurb, count)
        if updated == blurb:
            return m.group(0)
        changes.append((href, count, blurb, updated))
        if blurb.lower() in search:
            search = search.replace(blurb.lower(), updated.lower(), 1)
        elif search.endswith(" live"):
            search = search[:-5] + f" {updated.lower()} live"
        else:
            search = search + " " + updated.lower()
        return (m.group("pre") + search + m.group("mid") + updated
                + m.group("post"))

    new_html = TILE_RE.sub(repl, html)
    if changes and not check:
        assert new_html.count("G-BYF78C2JVQ") == html.count("G-BYF78C2JVQ")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new_html)
    return changes


def main():
    check = "--check" in sys.argv
    total = 0
    for country in COUNTRIES:
        for topic in TOPICS:
            for href, count, old, new in sync_intro(country, topic, check):
                total += 1
                print(f"{href}: rows={count} | {old!r} -> {new!r}")
        for href, count, old, new in sync_country(country, check=check):
            total += 1
            print(f"{href}: rows={count} | {old!r} -> {new!r}")
    print(f"{total} tile(s) {'would change' if check else 'updated'}")
    return 1 if (check and total) else 0


if __name__ == "__main__":
    sys.exit(main())
