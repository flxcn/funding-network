AI Evaluation Funding Ecosystem — Gephi export

Open funding-ecosystem.gexf in Gephi and import it as a directed graph.
The export contains 834 nodes and 1,011 edges, including all 457 atlas records.
It includes excluded and context records. Filter context=false for the default atlas scope.

The graph follows this path.
Funder/supporter → funding record → recipient

University affiliations attach to individual records, allowing university grouping
without merging distinct projects. An affiliation reflects the atlas's reported
research affiliation and does not establish the legal recipient.

Use node_type to distinguish entities from funding records. Entity roles identify
funders, recipients, and universities. Use channel and support_type on record
nodes to inspect funding types. A useful starting layout is ForceAtlas 2,
followed by label adjustment. Color by node_type or channel. Size by degree to
inspect connectedness.

Funding amounts are attributes on record nodes. Each award or round appears
once even when it has multiple funders. All edge weights are 1 and describe
relationships. They do not allocate money between funders.

The counted flag preserves the atlas's audited NSF and venture counting rules.
NSF uses fy2024, fy2025, and fy2026 obligations. Venture uses amount and currency.
The additional support layer has counted=false. It includes commitments,
expected contracts, in-kind support, related research acknowledgments, and
existing-round co-investors. Co-investor records have no separate amounts
and link to their original rounds.

Philanthropic records can overlap, including cohort totals and nested awards.
They have no aggregate dollar total. Separate currencies before aggregating.
Missing amounts are unknown. A funding record can describe an award,
commitment, contract, disclosure, or nonfinancial relationship. Read status,
note, qualifier, and source before interpreting any amount.

Fiscal years, dates, primary sources, additional sources, classifications,
and record IDs are retained. Records with unresolved years have no fiscal_year
attribute. The graph is static. Use fiscal_year and annual obligation fields
for time filtering.

Rebuild after changing the atlas data.
python3 funding-network/build.py
python3 funding-network/export_gephi.py

Source labels are preserved. No additional entity name consolidation is applied.
