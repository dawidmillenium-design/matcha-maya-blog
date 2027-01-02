"""Publish the selected city planners and editorial hubs with honest lastmod.

Maintain a versioned SHA-256 ledger to detect actual per-page source changes.
Unchanged pages retain their prior date or timestamp. Changed or new pages
receive the UTC time of this review/build, not a blanket sitewide timestamp.
The initial migration requires --baseline-ref for a known prior Git revision.
Sitemap omission is not a noindex directive.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from urllib.parse import quote
from xml.etree.ElementTree import Element, SubElement, ElementTree, register_namespace, parse

BASE = "https://dawidmillenium-design.github.io/matcha-maya-blog/"
ROOT = Path(__file__).resolve().parent
LEDGER = ROOT / ".github" / "sitemap-page-fingerprints.json"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
HUBS = {
    "index.html", "index2.html", "about.html", "hub.html", "compare.html",
    "comparison.html", "podcasts.html",
    "cartagena-creator-interview.html", "podcast story-boards-for-all-220-cities.html",
}

def selected_pages():
    for name in sorted(HUBS):
        if (ROOT / name).is_file():
            yield name
    for page in sorted((ROOT / "regions").glob("*.html")):
        yield page.relative_to(ROOT).as_posix()
    for page in sorted(ROOT.glob("*-coworking-guide.html")):
        yield page.name

def url_for(name):
    return BASE if name == "index.html" else BASE + quote(name)

def digest(data):
    return sha256(data).hexdigest()

def prior_dates():
    prior = {}
    if (ROOT / "sitemap.xml").is_file():
        for entry in parse(ROOT / "sitemap.xml").getroot():
            loc = entry.findtext(f"{{{NS}}}loc")
            lastmod = entry.findtext(f"{{{NS}}}lastmod")
            if loc and lastmod:
                prior[loc] = lastmod
    return prior

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-ref", help="Initial migration only: Git revision whose pages match the existing sitemap.")
    args = parser.parse_args()
    pages = list(selected_pages())
    previous = prior_dates()
    if LEDGER.is_file():
        if args.baseline_ref:
            parser.error("The fingerprint ledger already exists; do not reset it.")
        old = json.loads(LEDGER.read_text(encoding="utf-8"))["pages"]
    elif args.baseline_ref:
        old = {}
        for name in pages:
            if url_for(name) not in previous:
                continue
            result = subprocess.run(["git", "show", args.baseline_ref + ":" + name], cwd=ROOT, capture_output=True)
            if result.returncode:
                parser.error("Baseline missing a previously listed page: " + name)
            old[name] = {"sha256": digest(result.stdout), "lastmod": previous[url_for(name)]}
    else:
        parser.error("First use needs --baseline-ref with the prior reviewed revision; cannot infer historical timestamps.")
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    register_namespace("", NS)
    root = Element(f"{{{NS}}}urlset")
    updated = {}
    changed = []
    unchanged = []
    for name in pages:
        h = digest((ROOT / name).read_bytes())
        previous_row = old.get(name)
        if previous_row and previous_row.get("sha256") == h and previous_row.get("lastmod"):
            lastmod = previous_row["lastmod"]
            unchanged.append(name)
        else:
            lastmod = now
            changed.append(name)
        updated[name] = {"sha256": h, "lastmod": lastmod}
        entry = SubElement(root, f"{{{NS}}}url")
        SubElement(entry, f"{{{NS}}}loc").text = url_for(name)
        SubElement(entry, f"{{{NS}}}lastmod").text = lastmod
    LEDGER.parent.mkdir(exist_ok=True)
    ElementTree(root).write(ROOT / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    LEDGER.write_text(json.dumps({"version": 1, "pages": updated}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {len(pages)} editorial pages; changed {len(changed)}, unchanged {len(unchanged)}.")

if __name__ == "__main__":
    main()
