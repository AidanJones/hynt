# Regional technology coverage — first increment

<!-- FIGURES: current as of data revision 5f433377139a6eeaeacbdc894b70f8805b72c8b5; regenerate with `python -m pipeline.report_figures --write` -->
> **Figures current as of `5f43337`** — Sparse spread claims: 755 · Shared cell sets: 386 · S2 land cells: 8412 · Era chunks: 17 · Packed era bytes: 10925000 · Published atlas bytes: 14975624 · Technology packages: 7 · Technology attestations: 118 · Polity entities: 1444 · Polity shapes: 13412

Implemented locally on 23 November 2026; not published.

## American coverage correction

The 1771 North American gap was missing research, not historical absence. Added three sourced observations: early Harvard mathematical teaching (1636–mid-seventeenth-century window), Washington's copy books (c. 1745–1747), and an Inka accounting khipu (museum window 1425–1532). Sources are Harvard's scientific-instrument collection, the Library of Congress and the Smithsonian National Museum of the American Indian. Historical provenance is mapped rather than the current museum location.

Three additional regional hypotheses cover New England from a chosen mid-century 1650 milestone, selected Atlantic colonial connections from 1750, and selected Andean numerical-accounting regions from 1500. The existing independent Maya footprint remains. These boundaries are schematic; neither navigators' skills nor European arrival establishes maths in every American locality. The regional models indicate access to selected practices and retain that availability forward as a hypothesis, without claiming unchanged institutions or universal education.

The current dataset has 78 observations, 74 regional records, **206 sparse claims and 143 shared cell sets**. Seeded regional hypotheses wait for their specific evidence and retain its component limits. The earlier paper/printing expansion and later institutional/workshop additions are documented separately. See [the implementation](TECHNOLOGY_ROADMAP_IMPLEMENTATION.md). Historical coverage outside this catalogue remains partial.

## Correction: historical regional milestones

The initial modern-only increment produced an abrupt global change at 2021. This was a display benchmark, not a reconstruction of diffusion. Ten earlier mathematics footprints are now available in inferred mode, with **Next regional date** navigation that fits the selected region and hides mobile controls. The main First/Previous/Next milestone controls now include regional dates by default. Choose **Evidence dates only** to navigate observations separately; **Show a component** filters both.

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

The atlas now contains 206 sparse claims and 143 shared cell sets, including regional hypotheses, explicit mechanism scenarios and the bounded real-catchment pilot. Geometry remains shared. There are no daily world snapshots. Package revision hashes include curated coverage and its source metadata. No new schema version is required: the v2 sparse ledger now has regional claim bases and coverage references alongside direct, polity and reach claims. Consumers must classify by basis/reference rather than requiring every claim to have point evidence.

Rebuild with `python -m pipeline.technologies` followed by `python -m pipeline.spread`, or use the normal full pipeline. A geometry/cell-grid change still requires rebuilding map cells first.

## Remaining work

The implemented increments are documented in [TECHNOLOGY_ROADMAP_IMPLEMENTATION.md](TECHNOLOGY_ROADMAP_IMPLEMENTATION.md). They deliver the regional audit, component filters, combined journey, explicit mechanisms and a bounded terrain pilot. Global coverage is still incomplete. Follow-ups `hynt-1fk` and `hynt-omg` research geographical gaps and replace coarse modern benchmarks with regional evidence; `hynt-4bp` reviews finer components; `hynt-235`, `hynt-dkm` and `hynt-hc7` extend and calibrate contact models. Modern assumptions stay distinct from observations and do not backfill earlier dates.

## Scoped institutional evidence and subsequent research

Six documented curricular records cover England, India and South Africa with actual jurisdiction outlines and month/year activation precision. Specific documentation is listed before the generic global assumption and is visible in evidence-only mode. This demonstrates institutional presence, not universal proficiency, continuous policy or a first historical arrival. Historical source additions and remaining research are in [the follow-up implementation](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md).

The later New Zealand curriculum and Mexican workshop additions, including exact commencement, limited subject scope and production-vicinity assumptions, are documented in [the follow-up implementation](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md). The global modern fallback remains explicit.

The 9 December pass adds process-specific metal evidence, African cultivation/smelting and Maya calendar notation. Shared specimen links grant no new capabilities. Material-date research stays outside the ledger; [scope and sources](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md#regional-evidence-and-manuscript-review-hynt-rdp--9-december-2026).

France’s 1882 institutional records use dated metropolitan geometry, with separate writing-law and mathematics-study-plan dates. Early Rangihoua teaching and a named Maori learner provide independent access evidence before the 1878 New Zealand framework. See [scope and provenance](TECHNOLOGY_FOLLOWUP_IMPLEMENTATION.md#earlier-school-frameworks-and-observed-learning-hynt-2c5--9-december-2026).
