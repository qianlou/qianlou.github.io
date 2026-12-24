"""Render the four topic pages without depending on the homepage layout."""
from html import escape
import json
from pathlib import Path
import re
from string import Template
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cv"))
from records import TOPICS, GRANTS, PAPERS, TABLES, ordered_grants

TEMPLATES = ROOT / "scripts/templates"
LINKS = json.loads((ROOT / "scripts/paper-links.json").read_text())
OLD_ANCHORS = {"multiturnroute": "chain-of-route", "lamas": "orchestration",
               "openmarkx": "pro", "redphys": "realm"}
PROGRAMS = {
    "career": "https://www.nsf.gov/awardsearch/showAward?AWD_ID=2544047",
    "core": "https://www.nsf.gov/awardsearch/showAward?AWD_ID=2413232",
    "sfs": "https://www.nsf.gov/awardsearch/showAward?AWD_ID=2622846",
    "satc": "https://www.nsf.gov/awardsearch/showAward?AWD_ID=2523407",
    "reu": "https://www.nsf.gov/funding/opportunities/reu-research-experiences-undergraduates",
    "nih": "https://grants.nih.gov/funding/activity-codes/R01",
    "amazon": "https://www.amazon.science/research-awards",
}


def grant(key):
    year, details, project = re.findall(r"\{([^{}]+)\}", GRANTS[key])
    name, role = details.split(". ", 1)
    role = role.split(";")[0].rstrip(".")
    label = escape(name)
    if key in PROGRAMS:
        label = f'<a href="{PROGRAMS[key]}">{label}</a>'
    project = escape(project.replace(r"\&", "&"))
    if key == "amazon":
        project += " ($250K in AWS credits)"
    return (f'<li id="funding-{key}"><span>{year}</span><div><strong>{label}</strong>'
            f' &middot; {role}<br>{project}</div></li>')


def honors():
    rows = (ROOT / "cv/shared/awards.tex").read_text()
    for year, award in re.findall(r"\\cvitem\{\\textbf\{(\d+)\} (.+)\}", rows):
        text = escape(award)
        if award.startswith("ASEM-FL"):
            text = f'<a href="https://www.asemfl.org/rising-stars-portal/">{text}</a>'
        yield f"<li><span>{year}</span><div>{text}</div></li>"


def publication(number):
    slug = PAPERS[number]
    record = TABLES[slug]
    heading, rest = record.split("</b>", 1)
    title, rest = re.split(r"<br\s*/?>", rest, maxsplit=1)
    authors, rest = re.split(r"<br\s*/?>", rest, maxsplit=1)
    venue, extra = rest.split("</i>", 1)
    resources = re.findall(r'<a href="(https?://[^"]+)">([^<]+)</a>', extra)
    if slug in LINKS:
        url = LINKS[slug]
        resources = [(url, "Paper")] + [(u, l) for u, l in resources if "Code" in l]
    links = " ".join(f'<a href="{link}">{name.strip("[]")}</a>' for link, name in resources)
    old = f'<span id="pub-{OLD_ANCHORS[slug]}"></span>' if slug in OLD_ANCHORS else ""
    tag = heading.split("<b>")[1].strip("[]")
    tag = re.sub(r" (\d{2})$", r" 20\1", tag)
    return (f'<article id="pub-{slug}">{old}<div class="venue">{tag}</div>'
            f'<div><h3>{title.strip()}</h3><p>{authors.strip()}</p>'
            f'<div class="note">{venue.replace("<i>", "").strip()} {links}</div></div></article>')


def build(topic):
    data = TOPICS[topic]
    profile = (ROOT / f"cv/{topic}-profile.tex").read_text().strip()
    template = Template((TEMPLATES / "topic.html").read_text())
    body = (TEMPLATES / f"{topic}.html").read_text()
    research, projects, people = re.split(r"<!-- (?:PROJECTS|PEOPLE) -->", body)
    output = template.substitute(
        title=escape(data["title"]), pdf=data["pdf"], profile=escape(profile),
        research=research.strip(), projects=projects.strip(), people=people.strip(),
        publications="\n".join(map(publication, data["selected"])),
        funding="\n".join(map(grant, ordered_grants(topic))), awards="\n".join(honors()))
    ids = re.findall(r' id="([^"]+)"', output)
    missing = set(re.findall(r'href="#([^"]+)"', output)) - set(ids)
    if missing or len(ids) != len(set(ids)):
        raise ValueError(f"{topic}: missing anchors {missing} or duplicate IDs")
    (ROOT / topic / "index.html").write_text(output)
    print(f"{topic}: {len(data['selected'])} publications")


if __name__ == "__main__":
    for slug in TOPICS:
        if slug != "general":
            build(slug)
