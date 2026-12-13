# H3/S2 connectivity pilot — 6 December 2026

## Decision

Keep S2 as the published index. The useful next feature is a finer, weighted connectivity graph with explicit terrain and dated transport links. H3 is a viable derived representation for that graph, but this pilot does not justify migrating the ledger or replacing the viewer's grid.

The experiment compares S2 levels 6–9 and H3 resolutions 3–5 in three selected regions. It preserves original evidence records and sources, and writes no published atlas data. Both grids use the same land mask, positive-area membership policy, display simplification and coordinate rounding. The H3 overlap-candidate API is experimental, pinned to `h3==4.5.1`, and confined to development tooling.

Reproduce the spatial results with `python -m pipeline.h3_pilot`; run the shared browser suite for the decoding/rendering and source-click experiment. Geometry fixtures are regenerated under ignored `test-results/h3-pilot/`. Numerical results are in [the spatial report](benchmarks/h3-connectivity-pilot.json) and [the browser report](benchmarks/h3-browser-pilot.json).

## Storage result: hexagons do not automatically make the map smaller

The finer pair has reasonably similar full-cell areas in each region: S2 level 9 averages 256–267 km²; H3 resolution 5 averages 233–298 km². These are measured regional means, not a claim that the two resolutions are identical.

| Region | S2 L9 cells | H3 R5 cells | S2 payload gzip | H3 payload gzip | H3 difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Wales window | 165 | 189 | 5,393 B | 7,996 B | +48% |
| Selected Silk Roads window | 1,517 | 1,320 | 34,151 B | 48,984 B | +43% |
| Two Atlantic port regions | 254 | 270 | 7,076 B | 10,714 B | +51% |

The payloads include the same case provenance/context, land-clipped display geometry and cell properties. This is a regional experiment, not a projection of the complete atlas size. The geometric advantage of the existing simplified quadrilateral cells is material at these scales.

H3 does have a graph-storage advantage against **eight-neighbour** S2 in the larger Silk Roads example: the explicit adjacency graph compresses to 68,024 B versus 103,230 B. Including geometry, that example is about 15% smaller with H3 (117,008 B versus 137,381 B). The Wales and Atlantic combined payloads remain larger with H3. Against four-neighbour S2, H3's graph is larger in all three fine-scale examples. Adjacency can also be generated rather than shipped, so these are choices about graph representation, not an unavoidable runtime cost.

Both systems were measured with logical cell-set compaction too. Those member-set savings must not be confused with an equivalent simplification of exact polygon boundaries.

## Modelling result: connectivity matters more than cell shape

### Wales: a pass is lost at coarse scale

The barrier is an explicitly **synthetic** north/south divide with a test pass. No elevation model, real pass inventory or catchment dataset was imported. Archaeological iron observations are unchanged context; probe locations are not new findspots or evidence of iron smelting.

The current overview-scale S2 L6 graph cannot represent a path through the test pass. H3 R3 collapses the two probe locations into one cell, so the pilot marks its path cost unresolved rather than pretending that a barrier can be crossed for free. Fine H3 R5 and S2 L9 can both represent the pass.

With edge-only neighbours, the fine S2 path has a distance-weighted cost of 151.3; H3's is 115.7. Allowing S2 diagonal neighbours with geographic distance weights reduces S2's result to 113.6. This is why a comparison against only four-neighbour S2 would overstate H3's benefit. These costs are illustrative graph quantities, not measured historical journeys or travel times.

### Silk Roads: dates and explicit links do the work

The selected Aksu–Chuy connection uses vertices from the curated schematic route. Its dated network link changes the model's cost in both grids; the active/expired rule is independent of grid family. The Chinese paper observation is retained at its original coordinates outside the window, rather than re-created as evidence at an intermediate stop. Network exposure is not adoption.

### Atlantic: no fine global ocean grid is needed

Two local port-region grids are disconnected without an explicit maritime link, and connected with it, for both S2 and H3. The test link's date envelope and cost multiplier are scenario parameters, not a reconstructed voyage or a documented arrival front. A sparse long-distance edge avoids generating fine cells across the entire Atlantic.

## Membership and source fidelity

At H3 resolution 5, standard centroid filling misses roughly 1,944 km² of the Wales target, 5,415 km² of the Silk Roads target and 2,156 km² of the two Atlantic targets. Most of this is target-boundary coverage, not a discovery about historical land. The conservative candidate/intersection approach reduces the measured fine-scale uncovered area to 0.000 km² at the report's rounding precision for both systems; that is not a proof of exact geodesic containment.

Unit checks cover a small polygon with no H3 centroid inside, a seam-crossing cell, pentagonal adjacency, logical compaction and a child extending outside its geometric parent. Original dates, coordinates and references survive payload generation and decoding. Grid traversal does not create new observed seed evidence.

Browser measurements use the production gzip/checksum decoder and actual map worker/rendering, with local intercepted payloads. Representative cell clicks are checked after zooming into a substantial interior. They are not a guarantee that every rounded, subpixel coastal sliver can be selected at overview scale. Screenshots are saved locally under `test-results/h3-pilot-*.png`.

Timing and heap readings are exploratory: a phone-sized Chromium viewport uses the desktop GPU; local route fulfilment is not internet transport; observed JavaScript heap samples exclude GPU/native allocations. The browser report records platform, sample counts, load/render time, frame intervals and representative source-click results.

All 36 browser configurations passed their source click, with three decode/worker/render samples each (108 timing samples). The browser report was refreshed in the latest sequential regression run on 12 December 2026 against the updated viewer; the spatial comparison above retains its original fixtures. The source-click test pans a representative cell into the unobscured map area when a caveat or timeline covers it; the same geographic cell and original sources must still be clicked and verified. Medians of the per-configuration load medians were:

| Viewport | S2 | H3 |
| --- | ---: | ---: |
| Desktop | 360.2 ms | 351.0 ms |
| Phone-sized desktop browser | 360.2 ms | 360.1 ms |

Median reported p95 frame intervals were about 17.8–17.9 ms for both systems. The coarse observed heap high-water readings were the same across the two grid groups and viewports (about 167 MB); they do not isolate grid-specific memory or certify physical-device performance. Aggregate load medians differ modestly; these uncontrolled, unequal-work desktop measurements do not establish a rendering advantage or justify migration. No grid-specific memory advantage is demonstrated.

These aggregate timings mix several resolutions and different numbers of cells. Use the individual matched-scale rows in the JSON report for a specific comparison; the aggregates describe this experiment, not equal-work microbenchmarks or a production network speed claim.

## What this changes for the project

1. The three review bugs are fixed separately: incoming links survive queued playback writes, daily playback/dragging are throttled, and expired reach hypotheses leave the sidebar as well as the map.
2. S2 remains the stable storage/query index. The H3 dependency is development-only, and no H3 library or experimental geometry is shipped with the atlas.
3. `hynt-v3g` has since delivered a [bounded real-catchment pilot](TECHNOLOGY_ROADMAP_IMPLEMENTATION.md): level-12 S2/basin fragments, actual USGS WBD downstream relationships and distance-weighted contact. Real passes, historical waterways and broader regions remain follow-ups. Keep H3 as an alternative where its graph size or ecosystem helps a specific scenario.
4. Continue to use sparse dated claims and shared memberships. Smaller spatial cells cannot improve the precision of broad source dates or repair missing historical research.
