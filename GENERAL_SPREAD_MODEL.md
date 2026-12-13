# General evidence-rooted spread model

The default inferred map now evolves between evidence dates across all seven
technology packages and the evidenced crop/animal capabilities. It no longer
depends solely on fixed regional envelopes or edits for a particular display year.
Existing regional histories, polity assumptions and explicitly cited route models
remain separate layers of support.

## What drives the map

`pipeline/diffusion.py` builds a connected-land graph from the authoritative S2
land cells. Edges join geographic neighbours sharing actual land. Where a coarse
cell contains separate land fragments, only its anchor's connected fragment is
used for onward travel, so a cell containing several islands cannot bridge them.
Present-day geography is used; this is not a palaeocoast reconstruction.

Each independently entered attestation can start a scenario after the **latest
endpoint** of its dating window. Exact source days remain exact; a broad source
date is never sharpened into a precise historical arrival. Approximate coastal
context points can use an existing explicitly curated, source-linked vicinity
when the point itself falls outside the coarse land mask. Coordinates are retained.
There is no automatic nearest-mainland relocation. Missing roots are reported.

The model follows land paths from that evidence, using capability-specific
scenario parameters. It keeps one root and its citations throughout the path;
inferred cells, regional hypotheses and later conquests do not become independent
evidence roots. Additional real evidence automatically starts additional scenarios
on the next build. New overseas introductions require destination evidence;
existing explicitly cited route scenarios can be viewed separately. No ocean
crossings are fabricated from proximity alone.

The configuration is `pipeline/curated/diffusion-rules.json`. Current defaults:

| Scenario | km/year | Maximum path reach |
| --- | ---: | ---: |
| Knowledge | 10 | 2,500 km |
| General craft knowledge | 5 | 2,000 km |
| Industrial process knowledge | 2 | 750 km |
| Crops | 0.8, then 5 after 1500 CE | 1,800 km |
| Domestic animals | 3, then 8 after 1500 CE | 2,500 km |
| Domestic horse lineage | 8 | 3,500 km |
| Limited object access | 3 | 500 km |
| Goods exchange/access | 10 | 2,000 km |
| Printing craft knowledge | 40 | 3,000 km |

**These are selected, uncalibrated scenario assumptions.** They are not measured
historical speeds, confidence levels or a universal law. The 1500 transition is
an explicit approximation in the scenario clock, not a researched simultaneous
change everywhere. Changing a profile changes all applicable dates and roots;
there is no special rule for 1746. [Geography and technology diffusion research](https://www.nber.org/papers/w18534)
supports considering spatial constraints, but does not supply these parameters.
[European Neolithic research](https://doi.org/10.1371/journal.pbio.0030410)
does not validate rates for other crops, animals or technologies.

## Meaning and safeguards

Hatched cells indicate **possible access**, not uniform adoption, acreage,
literacy, manufacturing sites or current industrial capacity. Click a cell for
the dated evidence, component names, model arrival, parameter values and original
citations. Model arrivals use integer days for consistent playback and storage;
they do not have archaeological day-level precision.

Capabilities stay within their source. Imported paper does not establish a
papermill; an iron object does not establish smelting; goats do not establish
cattle, and ordinary mathematics does not establish algebra. Industrial scenarios
indicate possible access to process knowledge, not an invented operational plant.
The documented-activity view still uses explicit annual reports and sourced
operating/closure intervals. All evolving scenarios are excluded from evidence-only,
polity-only and documented-activity selections.

Introduction guards stop ancient Andean potatoes from filling the Amazon and
North America, African rice from becoming an Asian-rice origin, and early
Mesoamerican maize from automatically colonising northern North America. Separate
northern maize evidence starts its own scenario. North and South American roots
remain separate sectors; this is a conservative model guard requiring another
root, not a claim that travel through the isthmus was impossible. Latitude and
distance limits also bound the scenarios.

These guards are coarse. The model has no global crop-suitability, rainfall,
elevation, historical roads, river navigation, demographic adoption or declining
prevalence model. Existing local catchment experiments retain their own methods.
More shading does not mean these uncertainties have been resolved.

## Sources and coverage

The existing evidence catalogue supplies roots for writing, mathematics, algebra,
paper, printing and iron/steel processes as well as farming. This pass adds nine
agricultural contexts: Southwestern and Mississippian maize, Inca maize,
post-contact maize in Europe, China, Africa and India, early Jamestown chickens
and horses with the 1519 Mexican expedition. Four additional references are
retained with source roles and location/date caveats:

- [PRI cultural history of maize](https://evolution.earthathome.org/grasses/andropogoneae/maize-culture/).
- [USDA ARS maize journeys](https://www.ars.usda.gov/research/publications/publication/?seqNo115=154658).
- [Jamestown archaeological chicken remains](https://historicjamestowne.org/collections/artifacts/chicken-bones/).
- [AHA comparative historical accounts of the conquest of Mexico](https://www.historians.org/resource/what-the-textbooks-have-to-say-about-the-conquest-of-mexico-some-suggestions-for-questions-to-ask-of-the-evidence/).

Regional context coordinates are geographic indices, not claims of an exact first
farm. Conservative source windows can start scenarios later than actual arrival.
The catalogue remains selective. Global source gaps and additional establishments
remain in `hynt-2ed`; horse/camelid coverage in `hynt-1yl`; finer farm and industrial
geography in `hynt-72p`. Empirical parameter comparison/calibration remains in
`hynt-of5` / `hynt-q7n`. Existing held-out Neolithic baseline results are not
validation results for this new general model.

New follow-ons are `hynt-mqs` for sourced suitability/introduction regions and
boundary sensitivity, and `hynt-8n4` for missing regional capability roots and
unresolved coastal/island context locations. They supplement the existing
calibration and crop-history work rather than treating additional shading as
independent historical evidence.

## Storage and reproduction

Each scenario stores its root once and sparse `[cell index, day offset]` arrivals,
using lexicographically ordered S2 IDs. It does not store a world geometry snapshot
for each date. Browser materialisation converts offsets into absolute day bounds.
Geometry is reused from the shared grid. The offline `pipeline/diffusion-report.json`
records root/entry counts by package and capability, graph statistics, excluded
contexts and the complete parameter/geographic assumptions.

Historical regional metadata and annual reporting phases are published in separate
checksummed gzip sidecars. Python, browser and test readers hydrate both. Original
regional polygons remain in the compressed metadata, with bounds and provenance
hashes; camera navigation uses the bounds. This preserves source geometry and the
15 MB published-byte budget while accommodating evolving scenarios.

```powershell
python -m pipeline.technologies
python -m pipeline.spread
python -m pipeline.report_figures --write
```

Unit tests check time progression across every package, source uncertainty, day
boundaries, maximum path costs, disconnected land, crop introduction guards,
species/manufacturing separation, strict views and compressed hydration.
`tests/diffusion_e2e.py` exercises real source-panel clicks across all seven
packages on desktop and phone-sized viewports, using computed arrival dates
rather than one hand-picked year. [Verification](verification.md) records results.
