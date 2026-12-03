# AI Evaluation Funding Atlas

Open `dist/index.html` directly, or serve it on your computer:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory funding-network/dist
```

Run that command from the repository root, then visit http://127.0.0.1:8765. No build tools, libraries, or network services are required. External citations open only when clicked.

The default network samples recipients by funding channel. Search, filter, show all connections, or switch to Records. Enable context records for Harbor, Inspect, provisional amounts, and exclusions. Select nodes or links to inspect individual awards and rounds.

Run `python3 funding-network/build.py` from the repository root to rebuild the data after the audited sources change. The expanded venture audit replaces the older venture rows. NSF and philanthropic records come from the audited combined overview. Public funding and project context are kept separate. Investor links are partial and do not imply dollar allocations; the same underlying round can appear on multiple links. There is no cross-channel total.

Use **Explore Schmidt Sciences** to see the 27 AI Safety Science projects and 19 AI at Work studies. **Group by university** is enabled by default; turn it off to see leads separately. The grouping uses reported affiliations rather than inferred legal payees, and each project appears only once. Cohort totals are in a separate disclosure below the map.

Use **Explore additional support** to browse recipient disclosures and filter by support type. These records are generated from `recipient-support-audit.json` and excluded from audited dollar totals. Co-investor records link to the original rounds. Commitments, expected contracts, and in-kind support have their own categories.

**Over time** compares FY2024–FY2026 for the current search and channel. Select a year in a series to see the contributing records. NSF uses obligation years; venture rounds use the audited fiscal year and stay in their original currencies. Philanthropic and other context series show record counts, not dollar totals. Records without an assigned year appear separately.

The **Gephi network** view reads `dist/gephi-data.js`, generated alongside the
GEXF by `python3 funding-network/export_gephi.py`. Run that exporter after
rebuilding the atlas data. It shares the exported graph identities and
relationships and computes its layout in the browser. It includes zoom, pan,
node dragging, a keyboard-accessible node selector, shared filters, and the
record inspector with public-source links. University grouping places related
records near one another while preserving individual project nodes.
