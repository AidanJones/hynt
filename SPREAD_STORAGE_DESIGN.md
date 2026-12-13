# Geographic cells and subyear spread storage

The current [general spread implementation](GENERAL_SPREAD_MODEL.md) also stores
bounded source-rooted fronts as sparse cell indices and day offsets. It reuses
the S2 geometry, retains per-capability provenance and publishes historical
regional metadata in a checksummed compressed sidecar alongside the annual
production sidecar. It does not create annual or daily geometry snapshots.

Original research: 22 November 2026. The design below is retained as the decision record. Its S2/sparse-claim/day-navigation core has now been implemented; [MAP_CELLS_AND_TIME.md](MAP_CELLS_AND_TIME.md) records the actual level-6 grid, measured tradeoffs, schema, compatibility and remaining limits. The level-7 recommendation and v1 sizes below describe the proposal/baseline, not current production choices.

Use **map cells** in the interface and **hierarchical geographic cells** in the implementation. The broader established term is **discrete global grid system (DGGS)**. “Superpixel” usually suggests grouping neighbouring image pixels by appearance, which is a different problem. OGC describes global grid hierarchies with stable zone identifiers and spatial query operations. Using S2 or H3 does not itself establish compliance with every OGC DGGS requirement. [OGC terminology](https://ogcapi.ogc.org/dggs/).

The main recommendation is to store sourced observations and dated changes once, indexed by cells. Generate the map for the requested time. A daily-capable clock does not require a stored map for each day.

## Pre-migration implementation and measured sizes — 22 November 2026

At this baseline, the ledger contained 955 land-clipped 5° cells, 32 direct attestations and 22 grouped polity assumptions referencing 324 cell memberships. The cells are stable reporting indices; their east-west size varies with latitude. Small islands missing from the low-resolution land mask remain missing. The source geometry and original coordinates must survive any future indexing change.

`python -m pipeline.storage_study` reproduces [the measurement file](benchmarks/storage-study-2026-11-22.json) using only the standard library. It reproduces the archived v1 ledger for this table and separately reports the current shipped v2 partition sizes, without modifying the viewer.

| Measured baseline data | Raw bytes | Gzip bytes |
| --- | ---: | ---: |
| Complete regional ledger | 449,285 | 100,558 |
| Cell geometry and labels alone | 439,958 | 98,098 |
| Baseline claims and memberships without geometry | 9,318 | 2,085 |
| Experimental index with interned cell references and its ID dictionary | 14,691 | 4,078 |

Geometry dominates. The experimental index round-trips every ledger field, but is **larger** at this scale because its dictionary costs more than it saves. Keep the present grouped representation for now; separating stable geometry becomes useful when several layers or time partitions can reuse it. Compression figures are a reproducible local measurement, not a statement about current HTTP content encoding or future datasets.

For the same 32 direct evidence rows, a small binary experiment uses 512 bytes with two 32-bit year endpoints and 768 bytes with two 64-bit day endpoints. That is 8 extra bytes per row, not 365 rows per year. These totals exclude citations, geometry and indexes, and do not turn year-dated evidence into day-dated evidence.

## Choosing the cells

| Option | Advantages for this atlas | Tradeoff |
| --- | --- | --- |
| Existing 5° latitude/longitude cells | Already implemented, simple and cheap | Unequal ground area, very coarse, no useful nested refinement contract today |
| S2 spherical quadrilateral hierarchy | Exact parent/child partition, compact IDs, convenient variable resolution and region coverings | Areas vary; neighbouring cells are less uniform for a flow simulation |
| H3 mostly hexagonal hierarchy | Convenient neighbourhoods and flow analysis; useful alternative if modelling diffusion becomes central | Twelve pentagons per resolution, variable areas and approximate geometric parent containment |
| Polity or cultural polygons as the indexing grid | Historically meaningful labels | Borders move, overlap and are disputed; they cannot provide a stable universal partition |

S2 uses six spherical cube faces, each recursively split into four children, and 64-bit cell identifiers. Its cell unions can replace complete sets of children with their parent. This makes it my preferred pilot for storing mixed-resolution historical coverage. Keep exact source points/polygons alongside the covering cells. [S2 hierarchy and cell unions](https://s2geometry.io/devguide/s2cell_hierarchy.html).

H3 is a credible alternative, particularly for neighbour-based models, but logical parenthood does not guarantee geometric containment. Boundary-sensitive operations still need the original geometry. H3 cells are not all equal-area, and hexagons do not remove uncertainty in historical locations. [H3 indexing](https://h3geo.org/docs/highlights/indexing/), [H3 cell statistics](https://h3geo.org/docs/core-library/restable/).

Suggested S2 pilot levels are below. Counts are for the **whole globe**, including oceans, not a prediction of how many cells the atlas would populate. Average areas are not exact areas of individual cells. [S2 area statistics](https://s2geometry.io/resources/s2cell_statistics.html).

| Level | Global cells, calculated as 6 × 4^level | Average area, km² | Proposed use |
| --- | ---: | ---: | --- |
| 6 | 24,576 | 20,754.64 | Continental overview |
| 7 | 98,304 | 5,188.66 | Initial regional index |
| 8 | 393,216 | 1,297.17 | Better-supported local coverage |
| 9 | 1,572,864 | 324.29 | Selected boundary/detail tests |

Determine cell boundaries mathematically from the library and a versioned grid contract. Do not redraw them around each polity. Start with level 7 for indexing, retain point locations, and test finer coverings only where location precision, source geometry and rendering needs justify them. Do not populate every possible cell or treat a small cell as evidence of a precise location.

The pilot must test the antimeridian, poles, shared edges, islands and thin coastal polygons. Define cell-edge ownership deterministically. Use polygon intersection/coverage fractions for boundary cases; cell-centre tests alone can miss narrow regions. Derive fractions on the sphere or an appropriate equal-area projection. A land mask is a versioned rendering choice, not part of a cell's identity; oceans can still carry routes and evidence.

At low zoom, summarise child evidence counts. One attestation in one child must not become a claim that the whole parent adopted the technology. Collapse children into a full parent coverage claim only when every child has the same claim, interval, basis and provenance. Keep overlapping and contradictory claims separately.

## Store claims and changes rather than frames

Retain four separate concepts:

1. **Evidence:** technology, original site/geometry, source, original date expression, earliest/latest possible occurrence, date precision and calendar. A dating window is uncertainty about an observation, not a period of continuous use.
2. **Coverage claim:** a target geometry or shared cell-set reference, valid-time bounds where supported, basis (`direct`, `polity assumption` or another named model), seed evidence, method version and source identifiers. Multiple claims may coexist.
3. **Transmission relation:** sourced origin/destination, relation type and any supported time bounds. Chronological order or neighbouring cells alone does not establish a transmission.
4. **Derived index/cache:** cell → candidate claim IDs, sorted temporal boundaries and optional checkpoints for quick playback. These are rebuildable from the evidence and claims.

Store a polity coverage cell set once and reference it from claims that share the same footprint. Avoid repeating its cell list for every source or date. Store geometry once by ID/hash; use sorted cell IDs, shared dictionaries and compressed membership sets when measurement shows a benefit. Keep recorded/revised timestamps and supersession separately from historical occurrence dates, so a new scholarly interpretation can be audited without rewriting its supposed historical date.

The existing inference rule stays explicit: an evidence seed can support a dated polity assumption, but inferred cells do not seed further spread or later conquests. Persistent evidence history is separate from continuous adoption. Absence of a row means **unknown**, not “technology absent”. Withdrawal, loss of use and negative evidence require their own supported claims.

## Subyear time without false precision

Use a documented integer day coordinate for indexing, plus optional time-of-day only for sources that support it. A signed 64-bit day ordinal is simple and ample for the atlas's 300,000-year range; a signed 32-bit day ordinal also covers that range, but a 64-bit contract allows room for extension. JSON cell IDs should be strings, since full 64-bit cell IDs are not safe JavaScript `Number` integers. Binary IDs can be decoded as `BigInt` or pairs of 32-bit words.

Store original calendar, date label, precision (`day`, `month`, `year`, range or circa), and conversion method. A civil 1 BCE → 1 CE boundary must not introduce a displayed year zero. Astronomical year zero may be used internally only with an explicit conversion contract. Historical Julian, regnal and BP dates need calendar/epoch handling; do not feed BCE values through JavaScript `Date` or silently assume every original date is Gregorian.

Use half-open normalized bounds `[earliest, latest_exclusive)` for occurrence uncertainty, separate from coverage validity. A year-only observation occupies its entire possible year, retaining precision `year`; its January boundary is an indexing envelope, not an assertion that it happened on 1 January. Month-only dates behave similarly. Circa dates with no quantified error retain that qualification instead of invented margins. Route interpolation remains visually illustrative unless timed evidence supports it.

The storage study's proleptic Gregorian year-boundary helper tests arithmetic and BCE/CE continuity only; it is not a production historical-calendar converter. The current global timeline and share-link parser remain annual. The existing 1066 campaign-day control is an independent within-year view, not a general subyear data contract.

## Storage at a larger scale

An illustrative case with 100,000 cells, 100 technologies and 10,000 years gives these **uncompressed state-only** sizes, assuming one byte per state and 365 days per year:

| Representation | Calculated size |
| --- | ---: |
| One complete snapshot per year | 100 GB |
| One snapshot per month | 1.2 TB |
| One snapshot per day | 36.5 TB |
| Daily snapshots using a single bit per state | 4.56 TB |
| One million sparse change records at 32 bytes each | 32 MB, plus dictionaries, memberships, geometry, citations and indexes |

The sparse row example budgets 8 bytes for cell ID, 4 for technology ID, two 8-byte dates and 4 for a claim reference. Real multi-source metadata lives in referenced tables. It is a capacity calculation, not a measured production format or a fair full-fidelity comparison with a one-bit state model. Space depends chiefly on how many claims, changes and memberships we actually record. Dense, rapidly changing fields can favour arrays; sparse historical observations usually favour indexed records.

## Delivery and next implementation steps

Keep the static viewer and gzip JSON initially. Partition evidence by technology and coarse spatial parent; put available time bounds in a manifest. Use temporal searches and change boundaries to update the map, with sparse checkpoints only if measured seek time requires them. Geometry/index partitions should load by viewport and resolution, rather than shipping every fine global polygon to every phone.

For an expanded research pipeline, SQLite is a reasonable queryable authoring store; its R-tree can accelerate spatial/time candidate queries, followed by exact checks. Parquet/GeoParquet suits larger analytical exports, rather than introducing a large browser dependency now. PMTiles can package geometry tiles for range requests; it does not supply historical evidence semantics or time indexing by itself. [SQLite R-tree](https://www.sqlite.org/rtree.html), [GeoParquet geometry encoding](https://geoparquet.org/releases/v1.1.0/), [Protomaps delivery model](https://docs.protomaps.com/).

Next, pilot S2 levels 6–9 against the existing cells on real evidence and polity boundaries. Measure membership counts, coastal error, gzip transfer size, index/query time and phone rendering cost. Then define and test a versioned subyear claim schema, including uncertain dates, calendar conversion, source revision and URL round trips. Migrate only after those comparisons pass; keep an adapter for existing cell IDs and annual links. No grid library, database, tile service or viewer migration is introduced by this research increment.

## Implemented production-history extension — 12 December 2026

This pass demonstrates a further sparse representation: 87,250 numerical country/year values are retained in dictionary-encoded offline series, while the viewer ships 321 positive-presence phases (14,299 bytes compressed). Consecutive years share a phase only when the positive capability/source set is unchanged; missing and zero years break activity. Country geometry and S2 memberships are shared, and historical presence is independent of activity endpoints. Explicit local process cessation remains inspectable without treating an expired report as a closure. This avoids per-species/per-year world geometry and daily snapshots. [Implementation, provenance and limitations](CROPS_LIVESTOCK_AND_ACTIVITY.md).
