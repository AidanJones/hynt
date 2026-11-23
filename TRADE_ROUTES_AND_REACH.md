# Trade-route history and default inferred reach

Implemented locally on 22 November 2026. The atlas opens with writing and **Inferred reach** selected. Trade networks for the selected date are also enabled on a fresh view. Explicit layer selections and `tc=evidence` links remain respected.

## Explore areas and their evidence

Green cells and small pins index observations. Other shading represents model assumptions: ochre polity coverage, teal nearby reach, purple relocation corridors and blue-violet trade-network reach. Clicking an area opens its seed evidence, sources, dating limits and modelling rule. Evidence buttons lead to the original observation; trade-network models also open the relevant route's history. Larger point controls remain available in evidence-only mode and on hover/focus.

**Inferred reach** combines these models. **Polity assumptions only** retains just the dated-polity model; **Evidence only** removes the hypothesis footprints. The chosen mode survives a copied view link and reload.

The model inventory is now 88 claims: 32 direct observations, 22 polity assumptions, 32 local-distance scenarios, one relocation corridor and one curated trade-network scenario. No hypothesis creates additional seed evidence or recursively spreads to neighbours.

**23 November follow-up:** two [modern regional availability assumptions](REGIONAL_TECHNOLOGY_COVERAGE.md) bring the current total to 90. These use shared S2 cell sets and finite dates, with a separate blue display. They are not new archaeological observations or route evidence.

## Current model assumptions

Nearby reach uses an illustrative **100 km** metric buffer around each source anchor, clipped to the current land mask. It starts after the evidence window's latest possible day. The parameter is not a calibrated probability or a historically measured range. An imported object does not establish local manufacturing; a text does not establish widespread knowledge. Regional anchors retain their original location caveats.

The Caxton model joins the documented Bruges and Westminster relocation endpoints with a hypothetical buffered connector. The source supports the relocation, not its itinerary or intermediate adoption. The corridor appears after the destination's date; no daily travel speed, arrival front or unrecorded workshop is invented. The Baghdad–Segovia intellectual relation receives no such corridor because it does not identify a traveller or physical itinerary. [Merton College's Caxton account](https://www.merton.ox.ac.uk/library-and-archives/exhibitions/caxtons-first-edition-of-canterbury-tales).

Paper has an explicitly curated possible-reach model on the eastern Silk Roads network, linked to the Chinese paper source and the network's institutional reference. This is a possible exchange channel over the source/route time envelope, not evidence that paper arrived at every intermediate place simultaneously. A trade route is never automatically associated with every technology. [UNESCO's network description](https://whc.unesco.org/en/list/1442/).

## Trade history controls

Use **Explore trade-route history** or enable **Trade routes through history**. **Selected date only** shows catalogue phases whose broad envelopes include that date. **All catalogue periods** permits historical comparison, with inactive phases muted; these routes are not simultaneous. Search by network, place or goods, filter land/sea/canal routes, browse all entries, and select one to jump to its display period. **Show all routes for this filter** clears the route focus. **Fit route overview** returns to a global overview.

| Catalogue entry | Selected display envelope |
| --- | --- |
| Phoenician Mediterranean connections | c. 900–300 BCE |
| Incense Route, selected Negev branch | c. 300 BCE–200 CE |
| Silk Roads, Chang'an–Tianshan | c. 200 BCE–1600 CE |
| Silk Roads, Zarafshan–Karakum | c. 200 BCE–1600 CE |
| Indian Ocean monsoon networks | Selected 1st–15th-century phases |
| Trans-Saharan gold/salt connections | Selected 7th–14th-century phase |
| Grand Canal, selected early connections | c. 600–1299 CE |
| Grand Canal, selected later spine | c. 1300–2026 CE |
| Hanseatic connections | Selected 13th–16th-century phase |
| Qhapaq Ñan | Selected 15th–early 16th-century imperial phase |
| Manila–Acapulco exchange | 1565–1815 envelope |
| Santa Fe Trail | 1821–1880 commercial phase |
| Suez Canal | Opening 1869 onward, with a coarse major-closure mask |
| Panama Canal | Commercial opening 15 August 1914 onward |

These **14 phases are a starting global catalogue**, not an inventory of every historical route. Some are selected scholarly periods rather than full lifespans. Each record states what its dates mean. Grand Canal phases are separated to avoid projecting its later northern spine into its early history. The Suez mask conservatively excludes 1967–1975 as whole years; shorter closures and changing capacity are not fully modelled. Modern entries stop at the atlas's fixed 2026 endpoint and are not live traffic reports.

Lines connect selected place vicinities and sea control points. They are original schematic geometry, not copied survey maps or reconstructed voyage tracks. Ocean connectors split at the date line. Every entry includes its citations, goods/exchanges, date note and geometry caveat. The source catalogue is `pipeline/curated/trade-routes.json`; its packaged output is `atlas/data/trade-routes.json`.

## Valleys and storage cells

Keep S2 cells as stable storage/query identifiers. Add river catchments, connected valley corridors, passes and trade routes as geographic model memberships. A drainage basin can contain several socially disconnected tributaries; membership alone does not establish contact or adoption. Sea routes and mountain passes also connect communities across basin boundaries. River geography changes over historical and deep time.

[HydroBASINS](https://www.hydrosheds.org/products/hydrobasins) offers nested catchments and connectivity for a future reviewed terrain model. It has not been imported or used by the current distance buffers. Bead `hynt-v3g` tracks licensing/provenance review, suitable resolution, barriers, historical limitations and membership tests before valley-aware inference can be claimed.

## Build and verification

`python -m pipeline.trade_routes` validates and packages the catalogue. `python -m pipeline.spread` rebuilds it alongside technology hypotheses; the full/identity regional rebuild paths call the same builder. Hypothesis revision hashes cover technology evidence, route curation, grid contract, polity revision and model code. Public shards retain byte counts and checksums.

`tests/inferred_reach_e2e.py` checks default areas, real map clicks, evidence drill-down, source links, route timing, exclusion of intellectual-only corridors and evidence-only persistence. `tests/trade_routes_e2e.py` checks catalogue search/history/type filters, actual route clicks, Suez closure, Panama's exact opening, date-line handling, copied state and the paper-to-route link on desktop/mobile. Unit tests cover geometry, chronology and source-specific model eligibility. See [verification.md](verification.md) for current results. Changes remain local and unpublished.
