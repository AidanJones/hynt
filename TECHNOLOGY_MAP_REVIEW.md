# Technology maps: evidence, diffusion and modern coverage

<!-- FIGURES: current as of data revision 5f433377139a6eeaeacbdc894b70f8805b72c8b5; regenerate with `python -m pipeline.report_figures --write` -->
> **Figures current as of `5f43337`** — Sparse spread claims: 755 · Shared cell sets: 386 · S2 land cells: 8412 · Era chunks: 17 · Packed era bytes: 10925000 · Published atlas bytes: 14975624 · Technology packages: 7 · Technology attestations: 118 · Polity entities: 1444 · Polity shapes: 13412

Reviewed 23 November 2026. This is a review and implementation backlog, not a new adoption dataset. Reviewed the curated records, sparse claim builders, viewer/navigation code and the saved browser startup screenshot. The comparison with *Guns, Germs, and Steel* uses Diamond's own published explanation and the sources below; it is not a page-by-page review of the book or a reproduction of its maps.

**Implementation follow-up:** the [regional coverage foundation and modern endpoint](REGIONAL_TECHNOLOGY_COVERAGE.md) are now implemented locally. Historical findings below describe the original review baseline. Regional historical reconstruction remains open.

## Principal finding

The current atlas primarily maps a small selection of surviving observations plus exploratory footprints. It cannot yet show the historical extent of each technology. Broad modern mathematical presence should be visible in a spread atlas, rather than three ancient islands. This means mathematical knowledge being available in a region, not everyone being proficient or every mathematical technique being present.

| Package | Selected observations | Latest observation window ends |
| --- | ---: | --- |
| Farming | 7 | 4000 BCE |
| Iron | 5 | 100 CE |
| Algebra | 3 | 1145 CE |
| Printing | 4 | 1476 CE |
| Writing | 8 | 53 CE |
| Paper | 2 | 999 CE |
| Mathematics | 3 | 186 BCE |

These are dataset endpoints, not historical endpoints. Mathematics currently contains the Moscow Mathematical Papyrus, an Old Babylonian calculation and the Suan shu shu. The latest record does not mark the completion of its spread. Early surviving texts also cannot establish where practical calculation first existed.

## Review findings in priority order

1. **Missing regional and modern coverage.** Add dated, cited area claims alongside point observations. Start with mathematics and writing. Use regional syntheses, dated education/institutional records and documented production/use as appropriate to the technology. Do not manufacture an archaeological point for a regional source. A modern benchmark establishes presence by that benchmark, not its first arrival. UNESCO's global mathematics framework is a useful research lead and definition reference; its existence alone does not prove local adoption in every country or cell.
2. **Static proximity is not spread through time.** `pipeline/reach.py` gives every eligible observation the same illustrative 100 km buffer, then retains it. This neither captures long-distance teaching networks nor distinguishes object imports from production. Keep these optional scenarios visible as assumptions, but prioritise dated regional coverage and source-bounded mechanisms. Do not solve missing coverage by growing circles indefinitely.
3. **Retained history is different from continued adoption.** Direct observations and polity assumptions in `pipeline/spread.py` generally have no end date. This is explicitly retained evidence history, but the user wants likely presence at the selected date. Track occurrence, inferred arrival window and supported persistence separately. A polity footprint at the seed date is one coverage assumption, not evidence of later universal use, later conquests or uninterrupted practice.
4. **Packages need component-level meaning.** The source data already distinguishes cereal cultivation from livestock, iron objects from smelting, and mathematics from algebra. The area hypotheses currently reference the whole package. Propagate only the evidenced capability or an explicitly justified bundle; allow separate views for use, manufacture and teaching. Present independent traditions without invented connecting arrows.
5. **The overview obscures the story.** In the saved 117 CE browser view, polity colours compete with ochre technology shading; the journey says the latest selected writing record has been reached despite a timeline extending to 2026. Give technology coverage a clear legend and priority, include regional milestones in navigation, and keep research completeness separate from geographical spread. Review the changed view on desktop and mobile before release.

## What to take from Diamond

[Diamond's own explanation](https://jareddiamond.org/Jared_Diamond/Guns%2C_Germs%2C_and_Steel.html) connects the spread of food production and associated technologies with geography, environmental compatibility and contact. For this atlas, the useful design questions are: what moved, with whom, through which connections, and under which constraints? The map should show several linked developments rather than a single invention pin followed by uniform expansion.

Use distinct mechanisms: movement of farming communities; exchange of goods and practical knowledge; borrowing of an idea versus copying a technique; translation and teaching; relocation of craftspeople; and independent development. These are proposed atlas categories, not a claim that the book supplies dated evidence for each mapped region.

Do not encode an automatic east-west advantage for all technologies. A [2024 quantitative test](https://pmc.ncbi.nlm.nih.gov/articles/PMC10808877/) finds substantial within-continent variation in ecological barriers and cautions against the continent-wide simplification. Crop suitability, terrain and social contact should be examined separately. Algebra has different constraints from wheat or livestock.

Agriculture is a promising first calibrated diffusion case: [Pinhasi, Fort and Ammerman (2005)](https://pubmed.ncbi.nlm.nih.gov/16292981/) analyse dated European sites and distances; [Fort (2015)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4424695/) examines regional differences between population movement and cultural diffusion. Such regional studies can constrain scenarios; their parameters must not become universal technology speeds. Sea crossings and discontinuous movements also matter, as in [Zilhao (2001)](https://pmc.ncbi.nlm.nih.gov/articles/PMC61188/).

## Proposed coverage contract

Keep S2 as the storage/query index. Add source-defined regional geometries and memberships rather than replacing it with basin polygons. A regional claim should carry technology/component, meaning (use, production, teaching or availability), spatial scope, date interval and precision, sources, evidence/model status, and persistence limits. Reuse shared cell sets and sparse dated changes; daily navigation does not require daily world snapshots.

The default view should combine sourced area coverage with labelled inferences, as requested. A click must explain the source and the inference. Unknown areas remain research gaps. A modern broad-coverage claim can coexist with ancient evidence and later regional milestones without implying that all regions adopted together. [UNESCO's mathematics framework](https://www.uis.unesco.org/en/publication/global-proficiency-framework-gpf-mathematics) helps distinguish curricular knowledge from measured proficiency; additional geographically scoped evidence is needed for mapped coverage.

## Original ordered Beads follow-ups (now implemented within bounded scope)

1. `hynt-yyx` — dated regional and modern coverage, mathematics and writing first (P1).
2. `hynt-oey` — technology-specific mechanisms and dated connections (P2).
3. `hynt-v3g` — existing terrain/valley connectivity task; supports the mechanism model.
4. `hynt-dnb` — component controls, regional journey milestones and clearer overview (P2).

Acceptance should include an ancient, transitional and modern mathematics view; modern coverage must not backfill earlier dates. An imported iron object must not establish local smelting. A route must not establish adoption at every stop. Evidence-only mode must remain available. This review changes documentation and the backlog only; no new historical coverage has been asserted in the viewer.

## Implementation update — 8 December 2026

The review above describes the earlier baseline. The four requested increments now add a regional audit/source expansion, component filtering and combined milestone journey, explicit mechanism rules, and a real USGS WBD catchment pilot while keeping S2. [Implementation details, evidence limits and new Beads follow-ups](TECHNOLOGY_ROADMAP_IMPLEMENTATION.md). The broad research questions remain open; the pilot does not establish worldwide terrain-aware adoption.
