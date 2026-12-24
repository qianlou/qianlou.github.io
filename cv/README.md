# Shared topic pages and CVs

Run from the repository root with Python 3.9+ and Tectonic:

```sh
python3 -B scripts/build_topics.py
TECTONIC=/path/to/tectonic python3 -B cv/build.py
```

The pages are written to the four topic directories. PDFs go to `files/`;
intermediate files stay in ignored `cv/build/`. To rebuild just one CV, add
`--topic general`, `--topic ai-crypto`, `--topic agentic-ai`, `--topic ai-infra`
or `--topic ai-safety`.

- `topics.json` sets names, PDF filenames, selected publication numbers and grant priority.
- Each `*-profile.tex` is plain text shared by the page and CV. The `*-impact.tex` files are CV-specific.
- `shared/` holds the LaTeX format and common facts. Keep the grant keys after the percent signs.
- `../scripts/templates/` contains the page layout and topic research, projects and people.
- `paper-ids.json` maps CV numbers to table IDs in `../publications.html`.
  The topic pages read their citations from those tables; `../scripts/paper-links.json`
  supplies legacy full-text links.
- The CVs use `shared/publications.tex` for historical entries and `records.py` for
  newer citations from the website. Numbers 1-70 are retained; 71-77 cover SaTML
  and ICLR 2027. Two additional workshops appear separately. Topic CVs put selected
  papers first and include the remaining papers once each.

To add a paper, give its table a stable ID, map the next unused number to that
ID, update the expected range in `build.py`, and select it for relevant topics.
Rebuild both outputs and check the PDFs before publishing.
