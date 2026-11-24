# Regional technology coverage — first increment

<!-- FIGURES: current as of data revision 5f433377139a6eeaeacbdc894b70f8805b72c8b5; regenerate with `python -m pipeline.report_figures --write` -->
> **Figures current as of `5f43337`** — Sparse spread claims: 114 · Shared cell sets: 74 · S2 land cells: 8412 · Era chunks: 17 · Packed era bytes: 10925000 · Published atlas bytes: 14342019 · Technology packages: 7 · Technology attestations: 35 · Polity entities: 1444 · Polity shapes: 13412

Implemented locally on 23 November 2026; not published.

## American coverage correction

The 1771 North American gap was missing research, not historical absence. Added three sourced observations: early Harvard mathematical teaching (1636–mid-seventeenth-century window), Washington's copy books (c. 1745–1747), and an Inka accounting khipu (museum window 1425–1532). Sources are Harvard's scientific-instrument collection, the Library of Congress and the Smithsonian National Museum of the American Indian. Historical provenance is mapped rather than the current museum location.

Three additional regional hypotheses cover New England from a chosen mid-century 1650 milestone, selected Atlantic colonial connections from 1750, and selected Andean numerical-accounting regions from 1500. The existing independent Maya footprint remains. These boundaries are schematic; neither navigators' skills nor European arrival establishes maths in every American locality. The regional models indicate access to selected practices and retain that availability forward as a hypothesis, without claiming unchanged institutions or universal education.

The current dataset has 35 observations, 15 regional records (13 historical maths hypotheses plus two modern assumptions), **114 sparse claims and 74 shared cell sets**. Historical coverage outside this catalogue remains partial.

## Correction: historical regional milestones

The initial modern-only increment produced an abrupt global change at 2021. This was a display benchmark, not a reconstruction of diffusion. Ten earlier mathematics footprints are now available in inferred mode, with **Next regional date** navigation that fits the selected region and hides mobile controls. The existing evidence-date buttons still navigate observations separately.

| Selected regional milestone | Display starts |
| --- | --- |
| Nile valley calculation | c. 1850 BCE |
| Mesopotamian calculation | 1600 BCE, after the selected evidence window |
| Eastern Mediterranean geometry | 250 BCE, conservative display date |
| Chinese practical mathematics | 263 CE, Liu Hui commentary |
| Northwestern/central Indian mathematics | 628 CE, Brahmagupta |
| Maya calculation and calendars | 900 CE, conservative late Classic milestone |
| Eastern Arabic mathematical networks | 1000 CE |
| North African/Iberian networks | 1200 CE |
| Italian merchant arithmetic | 1300 CE, after the thirteenth-century interval |
| Western European practical arithmetic | 1600 CE, after the sixteenth-century interval |

These are **regional hypotheses**, not ten new findspots or first-arrival dates. Original schematic envelopes cover selected contact regions; sources support mathematical traditions, not exact boundaries or adoption by everyone within them. Continued coverage is retained as a hypothesis. Independent Maya mathematics is not linked to Eurasian transmission. The Danna thesis is used only through its public repository abstract; its embargoed full text was not consulted.

This correction initially brought the total to 100 sparse claims and 63 shared cell sets; the American additions above extend it further. Worldwide coverage still begins at the explicitly chosen 2021 modern benchmark. Historical blanks outside these selected footprints remain research gaps, not absence of maths. This is a regional starting catalogue, not a complete global diffusion reconstruction; it does not establish that maths first became worldwide in 2021.

## Original modern endpoint increment

Mathematics and writing now have a **Modern coverage · 2026** button above the timeline. It selects the default inferred mode, hides polity/trade overlays and shows broad modern availability in blue. Click a cell for the claim, components, source and limitations. Evidence-only and polity-only modes exclude these modern assumptions. Existing source markers remain separate.

The first two records are explicitly **regional availability assumptions**, displayed from 2021 through the atlas's 2026 endpoint. The 2020 UNESCO mathematics and reading frameworks provide context, not proof of universal adoption. The 2021 boundary is a chosen modern display benchmark, not the arrival date of either technology. All present-day land cells provide a coarse display, including uninhabited areas; this is neither a local proficiency survey nor a claim that every settlement has equal access. No earlier spread dates have been invented.

## Data and storage

`pipeline/curated/technology-coverage.json` contains independent regional records with technology, components, meaning, sources, date limits and either a world-land scope or original Polygon/MultiPolygon geometry. `pipeline.technologies` validates and publishes them alongside the selected observations. `pipeline.spread` intersects regional geometry with existing S2 cells and shares the resulting cell memberships. It emits finite half-open validity intervals and distinct coverage IDs, without creating artificial point attestations or recursive seeds. Global coverage shares one target set across both packages.

The atlas now contains 114 sparse claims and 74 shared cell sets: the earlier 88 claims plus the modern regional assumptions and the American additions. Geometry remains shared. There are no daily world snapshots. Package revision hashes include curated coverage and its source metadata. No new schema version is required: the v2 sparse ledger now has regional claim bases and coverage references alongside direct, polity and reach claims. Consumers must classify by basis/reference rather than requiring every claim to have point evidence.

Rebuild with `python -m pipeline.technologies` followed by `python -m pipeline.spread`, or use the normal full pipeline. A geometry/cell-grid change still requires rebuilding map cells first.

## Remaining work

This fixes the modern endpoint and adds the regional-data foundation. It does not yet reconstruct the intervening spread. Bead `hynt-yyx` remains in progress for sourced regional/historical adoption milestones, particularly outside the existing ancient records. The next content pass should use geographically scoped sources rather than treating a global educational framework as local evidence. `hynt-oey` tracks mechanisms; `hynt-dnb` tracks component controls and fuller journey integration. Modern coverage is currently a separate button, not an invented evidence milestone.
