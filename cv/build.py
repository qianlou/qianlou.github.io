#!/usr/bin/env python3
"""Build general and topic CVs from one format and publication record."""
import os
import argparse
import re
import shutil
import subprocess

from records import ROOT, TOPICS, PAPERS, GRANTS, citation, ordered_grants


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", choices=TOPICS, help="Build only this CV (default: all).")
    args = parser.parse_args()
    compiler = os.environ.get("TECTONIC") or shutil.which("tectonic")
    if not compiler:
        raise SystemExit("Set TECTONIC to the path of the tectonic executable.")
    records = (ROOT / "shared/publications.tex").read_text().splitlines()
    pubs = {int(re.match(r"\\cvpub\{\[(\d+)\]", row)[1]): row for row in records if row}
    assert len(pubs) == len(records)
    for i, slug in PAPERS.items():
        if i not in pubs:
            pubs[i] = citation(slug, i)
    assert set(pubs) == set(range(1, 78))
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "shared", build / "shared", dirs_exist_ok=True)
    for source in ROOT.glob("*-*.tex"):
        shutil.copy2(source, build / source.name)
    for topic, data in TOPICS.items():
        name, title = data["pdf"], data["title"] + " CV"
        selected = set(data["selected"])
        assert selected <= pubs.keys() and len(selected) == len(data["selected"])
        if args.topic and topic != args.topic:
            continue
        url = "https://www.qlou.org/" + ("" if topic == "general" else topic + "/")
        parts = [r"\input{shared/format.tex}",
                 r"\hypersetup{pdftitle={Qian Lou - " + title + "}}",
                 r"\begin{document}", r"\cvheader{" + url + "}",
                 r"\cvsection{Research Profile}",
                 r"Qian Lou is an assistant professor at the University of Central Florida and leads "
                 r"\href{https://github.com/loopleap-lab}{LoopLeap Lab}.",
                 r"\input{" + topic + "-profile.tex}",
                 r"He received the 2026 NSF CAREER Award and previously worked as a senior research scientist at Samsung Research America."]
        parts += [r"\input{shared/" + section + ".tex}" for section in ["background", "awards"]]
        parts.append(r"\cvsection{Grants and Research Support}")
        parts.extend(GRANTS[k] for k in ordered_grants(topic))
        parts += [r"\input{" + topic + "-impact.tex}", r"\input{shared/patents.tex}"]
        groups = [("Publications", set(pubs))] if topic == "general" else [
            ("Selected " + title.removesuffix(" CV") + " Publications", selected),
            ("Additional Publications", set(pubs) - selected),
        ]
        for heading, ids in groups:
            parts.append(r"\cvsection{" + heading + "}")
            parts.append(r"{\footnotesize\itshape * Students and staff under my supervision."
                         + (" Original publication numbers are retained." if topic != "general" else "") + r"\par}\vspace{3pt}")
            parts.extend(pubs[i] for i in sorted(ids, reverse=True))
        parts += [r"\cvsection{Additional Workshop Papers}",
                  citation("trojfair"), citation("cryptotrain")]
        parts += [r"\input{shared/professional.tex}", r"\end{document}"]
        source = build / (name + ".tex")
        source.write_text("\n".join(parts) + "\n")
        subprocess.run([compiler, "--keep-logs", "--outdir", str(build), str(source)], cwd=ROOT, check=True)
        shutil.copy2(build / (name + ".pdf"), ROOT.parent / "files" / (name + ".pdf"))


if __name__ == "__main__":
    main()
