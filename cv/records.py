"""Records shared by the topic pages and academic CVs."""
from html import unescape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
TOPICS = json.loads((ROOT / "topics.json").read_text())
PAPERS = {int(k): v for k, v in json.loads((ROOT / "paper-ids.json").read_text()).items()}
TABLES = dict(re.findall(r'<table id="([\w-]+)" class="imgtable pubentry">(.*?)</table>',
                         (ROOT.parent / "publications.html").read_text(), re.S))
GRANTS = {}
for row in (ROOT / "shared/grants.tex").read_text().splitlines():
    if row.startswith(r"\cvgrant"):
        grant, key = row.split(" % ")
        GRANTS[key] = grant


def ordered_grants(topic):
    priority = TOPICS[topic]["priority"]
    return dict.fromkeys([*priority, *GRANTS]).keys()


def citation(slug, number=None):
    """Use the web record for recent papers, preserving historic CV numbering."""
    body = TABLES[slug]
    match = re.search(r'</b>\s*(.*?)\s*<br />\s*(.*?)\s*<br />\s*<i>(.*?)</i>', body, re.S)
    if not match:
        raise ValueError(f"Malformed citation: {slug}")
    title, authors, venue = (unescape(s).replace("&", r"\&") for s in match.groups())
    authors = authors.replace("Qian Lou", r"\underline{Qian Lou}")
    venue = re.sub(r"(\([A-Za-z]+\))", r"\\textbf{\1}", venue)
    prefix = f"[{number}] " if number else ""
    return rf"\cvpub{{{prefix}{authors}, {title}. In {venue}.}}"
