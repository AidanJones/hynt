# Technology and knowledge layer

<!-- FIGURES: current as of data revision 5f433377139a6eeaeacbdc894b70f8805b72c8b5; regenerate with `python -m pipeline.report_figures --write` -->
> **Figures current as of `5f43337`** — Sparse spread claims: 755 · Shared cell sets: 386 · S2 land cells: 8412 · Era chunks: 17 · Packed era bytes: 10925000 · Published atlas bytes: 14975624 · Technology packages: 7 · Technology attestations: 118 · Polity entities: 1444 · Polity shapes: 13412

## Current implementation

The default is now inferred reach, with evidence available through map clicks and a separate evidence-only mode. [TRADE_ROUTES_AND_REACH.md](TRADE_ROUTES_AND_REACH.md) records local/route assumptions and the independent historical route catalogue.

Updated 12 December 2026: **seven packages, 109 attestations, 125 catalogue source references, 407 regional records and four cited connections**. Packages are farming/herding, ironworking, mathematics, algebra, printing, writing and paper. [Regional coverage](MAP_CELLS_AND_TIME.md) now uses 8,412 S2 land cells, sparse claims and optional polity assumptions. Local navigation includes **Explore technology spread**, combined first/previous/next milestone buttons (with an evidence-only journey option), component filtering, a package-start action, day navigation and download retry. See [usability QA](technology-usability-report.md) and [behaviour scenarios](tests/BEHAVIOURS.md). The latest changes are local; publication is a separate step.

The source inputs are `pipeline/curated/technologies.json`, `technology-expansion.json`, `technology-regional.json`, `technology-americas.json`, `technology-expansion-2026.json`, `technology-research-2026.json` and `technology-dispersal.json`; object/provenance context is in `technology-context.json`. `python -m pipeline.technologies` merges and validates them. Component assignments, regional coverage, explicit mechanisms and pinned catchments are described in [the roadmap implementation](TECHNOLOGY_ROADMAP_IMPLEMENTATION.md). Day navigation retains source calendar and precision. The [original proposal](SPREAD_STORAGE_DESIGN.md) and [storage guide](MAP_CELLS_AND_TIME.md) distinguish design history from the migrated schema. Earlier increments below retain their original counts.

## Coverage expansion on 15 November 2026

The selection now has **six packages, 23 attestations and 19 source references**. Writing and paper join farming, ironworking, algebra and printing. Added records cover New Guinea cultivation, Mexican maize/squash, Uruk records, Shang inscriptions, Welsh iron objects, Meroe production, Brahmagupta's work at Bhinmal, Cai Lun's traditional report and an Egyptian paper object. These add regional evidence, not new unsupported transmission arrows.

Additional editable records live in `pipeline/curated/technology-expansion.json`; the pipeline merges that file with the initial compilation and rejects duplicate IDs. BP-dated records retain their original calibrated ranges and use a fixed 1950 CE epoch. The civil-year conversion explicitly skips year zero; the original BP labels remain visible.

The earlier starting-selection notes below are retained for context; the expansion supersedes their counts and the gaps it fills. The layer is still a small selection, with particularly sparse coverage of South America, much of Africa and many independent mathematical traditions.

Added 15 November 2026. The original curated compilation is in `pipeline/curated/technologies.json`; run `python -m pipeline.technologies` to validate and package it independently of the polity rebuild. The full build runs this step too.

- Four selectable packages: farming/herding, ironworking, algebra and movable-type printing.
- Thirteen dated attestations with nine cited institutional or scholarly references.
- Two evidenced connections: Arabic algebra to Robert of Chester's Latin translation, and Caxton's move from Bruges to Westminster. Lines are schematic connections, not reconstructed travel paths or simulated transit durations.
- Timeline extended to 10,000 BCE to make early farming evidence accessible. Polity coverage still begins in 3400 BCE; earlier years show the technology layer and an explicit coverage notice.
- “Recorded by this year” accumulates past evidence. It does not assert that a technology stayed in use or that everybody in a surrounding area adopted it. “Dated to this year” restricts markers to the cited date interval.
- Hollow markers mean the selected year is inside a dating window. Approximate singleton dates remain labelled approximate in details; they are not silently given invented error bars.
- Regional, city and site-vicinity anchors are distinguished. Coordinates are illustrative geography, not territorial extents or surveyed locations. Package components and components actually evidenced at each marker are listed separately.
- No Korea-to-Mainz printing arrow, Tell Hammeh-to-Beth-Shemesh iron transfer, or global adoption polygons are inferred merely from chronological order.

## Limits

This is a small curated selection, not a global inventory or technology ranking. Africa, the Americas, South Asia and many independent traditions still require expansion. The current selection includes writing, paper, mathematics, farming in New Guinea and Mexico, Welsh iron objects and Meroe production; it does not establish universally earliest invention or adoption dates. Steel is not yet a separate researched package. Guns, Germs, and Steel is inspiration for the feature, not the sole authority for its evidence.

The Britain/Wales evidence layer is now implemented separately, with archaeological sites, metalwork, named rulers and community attestations. Its interpretation rules and starting selection are recorded in `PRE_ROMAN_BRITAIN.md` and Bead `hynt-britain`.

## Subsequent component and source review

[The six follow-up passes](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md) add scoped curriculum documentation, African/South Asian/Maya evidence, distinct iron/steel production and woodblock-print use, crop/species and mathematical components, source-limited mechanisms, Welsh river context and terrain sensitivity. Regional institutional evidence is distinct from the legacy global availability fallback; neither is a proficiency survey.
