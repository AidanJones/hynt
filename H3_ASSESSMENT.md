# H3 for the Human History Atlas

Assessed 6 December 2026 against the current S2-based atlas and official H3 4.x documentation. This is an architectural recommendation, not an implemented or measured H3 prototype. Bead `hynt-m2u` tracks the pilot.

**Implementation follow-up:** the [measured pilot](H3_PILOT_RESULTS.md) is now implemented. It supports keeping S2 as the primary index: weighted connectivity works with both grids, and H3 has mixed storage trade-offs rather than a general win. The assessment below records the original proposed experiment.

## Recommendation

Keep S2 as the stable published index for now. Pilot H3 as a derived neighbourhood/connectivity graph for technology-reach scenarios. Compare that with an S2 adjacency graph too: a weighted network is useful regardless of cell shape, so H3 should demonstrate a benefit before we maintain two grids or migrate stored claims.

The main opportunity is **better spatial modelling**, not an automatic storage saving. Sparse dated claims, shared target sets, geometry reuse and change boundaries already provide the project's important storage savings. Changing squares to hexagons does not fill gaps in historical research, establish an adoption date or calibrate a probability.

## Where H3 could help

| Atlas requirement | Potential H3 use | Still needs separate data/rules |
| --- | --- | --- |
| Likely nearby contact | Neighbour cells form a convenient local graph with mostly six-way adjacency | Terrain barriers, population/contact assumptions and technology-specific eligibility |
| Valleys and rivers | Attach catchment/corridor memberships and costs to cells and connecting edges | Reviewed basin geometry, river connectivity, passes, historical geography and flow direction |
| Trade and migration | Directed local edges plus explicit long-distance network links | Dated route phases, ports, sea crossings and evidence for associating a technology with a route |
| Map overview and detail | Coarser aggregation and finer local computation | Source precision and geometric overlap checks; small cells do not make uncertain records precise |
| Evidence density/research gaps | Aggregate source counts at different scales | Sampling bias and the distinction between an unresearched area and historical absence |

H3 supplies [neighbour traversal](https://h3geo.org/docs/api/traversal/) and [directed-edge flow indexing](https://h3geo.org/docs/highlights/flowmodel/). The weighted contact model above is our proposed application of those APIs, not a historical capability supplied by H3. A river can help transport along one edge and obstruct crossing another; one basin membership must not automatically light up every tributary. Maritime links must be explicit rather than disabled by a land-only cell mask.

## Resolution and storage

[Official H3 statistics](https://h3geo.org/docs/core-library/restable/) give:

| H3 resolution | Whole-globe cells, including oceans | Average hexagon area | Proposed experiment |
| --- | ---: | ---: | --- |
| 3 | 41,162 | 12,393 km² | Coarse comparison with the current overview grid |
| 4 | 288,122 | 1,770 km² | Regional contact modelling |
| 5 | 2,016,842 | 253 km² | Selected valleys, coasts and transport corridors |

These are vendor grid statistics, not measured atlas land counts or wire sizes. Cell areas vary; there are twelve pentagons at every resolution. S2 level 6 has 24,576 cells globally by its six-face/four-child construction, while the current atlas ships 8,412 land-intersecting cells. A similarly numbered H3 resolution is not a comparable physical scale. Benchmark at matched area as well as matched cell count. [S2 hierarchy](https://s2geometry.io/devguide/s2cell_hierarchy).

Avoid precomputing the whole fine-resolution world for each technology or date. Retain sparse claims and shared memberships; generate/cache graph work only for the selected scenario. H3 compaction can reduce complete logical child sets, but its actual compressed transfer size must be measured against our existing shared gzip shards. No storage improvement is claimed yet.

## Important differences from S2

- **Hierarchy:** H3's parent/child relationship is exact as an index but not an exact geometric subdivision. A child can cross the parent's geographical boundary. This matters for polity membership, evidence clicks and coarse aggregation. Preserve authoritative point/polygon geometry and verify overlaps instead of interpreting an H3 parent as a surveyed covering polygon. [Official indexing guidance](https://h3geo.org/docs/highlights/indexing/).
- **Polygon membership:** standard `polygonToCells` uses cell-centroid containment. Our current ledger uses positive-area intersection. A direct replacement would change coastal, island, narrow-valley and border claims. Define membership explicitly and test small features; centroid inclusion is not equivalent to full containment or any overlap. [Region API](https://h3geo.org/docs/api/regions/).
- **Distances and exceptions:** grid distance counts adjacent-cell hops, not kilometres or travel time. `gridDistance` can fail across resolutions, at long distances and around pentagonal distortion. Use safe traversal and geographic/graph fallbacks; do not make arrival dates equal to hop counts. [Traversal API](https://h3geo.org/docs/api/traversal/).
- **Identifiers:** H3 indexes are 64-bit values with a canonical hexadecimal string representation. Use strings in JSON/ordinary JavaScript; do not round-trip them through an unsafe integer `Number`. Namespace new IDs (for example `h3:4:...`) and version the grid contract. [Index representation](https://h3geo.org/docs/core-library/h3Indexing/).

## A small pilot before migration

1. Preserve the S2 ledger and original observations. Build derived H3 memberships at resolutions 3–5 for Wales/coastal valleys, one Silk Roads segment and selected Atlantic ports. Keep evidence, local contact, route exposure and adoption as distinct claims.
2. Compare H3 with S2 at matched physical scales, using the same geographic source mask and uncertainty rules. Include a small island, a thin corridor, a mountain divide, an antimeridian crossing and pentagon-adjacent cells.
3. Add dated weighted graph edges for river travel, overland barriers and selected sea links. A scenario can expose plausible connected areas, but inferred areas must not become new observed seed evidence. Do not infer daily travel speeds or exact arrival fronts from broad source windows.
4. Measure build time, actual membership counts, geometry/target gzip bytes, peak browser memory, first meaningful render, pan/zoom responsiveness and map-click/source fidelity on desktop and mobile-sized viewports. Physical-device checks remain separate.
5. Adopt H3 only where it improves the model or measured behaviour enough to justify migration cost. If it does, version the ledger and derive a geometry-based crosswalk; do not translate every S2 ID into one H3 ID or assume exact parent containment. Until then, H3 remains a model-specific derived representation rather than a second primary source of truth.
