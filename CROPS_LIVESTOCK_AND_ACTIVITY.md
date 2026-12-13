# Crops, livestock and dated production — 12 December 2026

Hynt separates **where a selected source places a technology, plant or animal in
history** from **where dated sources document activity**. A crop's arrival,
its cultivation, a harvested quantity, imported food and a manufacturing plant
are different observations. A plant closure does not establish lost knowledge
or national inability to produce.

## Use the viewer

The default view also uses a [general time-dependent spread model](GENERAL_SPREAD_MODEL.md)
across all evidenced capabilities. Hatching shows possible source-connected access,
not measured cultivation or breeding. New independent introduction evidence
automatically starts additional scenarios; they are not tied to one example year.

Open the technology controls and use **Potatoes**, **Rice**, **Chickens**,
**Cattle** or **Steel production**. Alternatively, choose Farming & herding and
select a crop or domesticated animal under **Show a component**. Crop and animal
options are grouped. Ironworking separates steel production, crucible steel,
Bessemer steel and blast-furnace ironmaking from objects and other processes.

- **Recorded by this year** retains selected historical observations and
  explicitly labelled reach assumptions. It does not assert continuing use.
- **Dated to this year** filters the source's dating window. An archaeological
  dating window is not an operating lifespan.
- **Documented activity at this date** selects only explicit activity periods
  and reporting years. Historical polity/contact scenarios are excluded.
- **Latest documented activity** jumps to the available source year rather than
  inventing a current observation. Crop/livestock reporting ends in 2024; the
  selected steel-country comparison is for 2025.
- Grey crossed markers keep explicitly ceased processes inspectable. Ordinary
  expired reports remain unknown after their endpoint; they do not acquire a
  closure marker. Click any feature for the source, date role and scope limits.

The evidence-date controls become activity-date controls in the activity view.
They include period starts and ends; moving the ordinary year/day controls
still works. Share links retain `tm=active` and the selected species/process.
The Help popup and Map key explain the controls and symbols. For packages without activity intervals, the modern-availability action remains reachable and explicitly changes back to the separate availability view. Regional list selection also uses the shared date-line-safe camera policy.

## Historical evidence added

This pass adds **31 observations across all seven packages** and twelve bounded
historical vicinity hypotheses. The catalogue contains 118 observations, 125
source references and four cited connections. These are selected records, not
exhaustive first-adoption histories.

| Package | Selected additions | Important distinction |
| --- | --- | --- |
| Farming | Potatoes in the Andes, Spain, India, coastal China, Aotearoa and contemporary Chiloé; rice at Shangshan and an independent African-rice history; goats at Ganj Dareh; chickens in Thailand and Mediterranean Europe; horse ancestry; Skara Brae stock; Atlantic livestock and mainland cattle introductions | Rounded historical summaries, genomic reconstructions, archaeological contexts, transport and cultivation are identified separately. |
| Ironworking | Sheffield Bessemer production, Edgar Thomson Works, Workington converter retirement, Port Talbot legacy-route operating era and closure | Named processes and facilities; no inference that a whole country lost steelmaking or that a planned replacement is already operating. |
| Algebra | Qin Jiushao's 1247 treatise and the 1545 Nuremberg publication of Cardano's *Ars magna* | Authorship, publication and invention locations differ. No unsupported route connects independent mathematical histories. |
| Mathematics | Euclid's geometric exposition and calculation/surveying in Qin's treatise | Selected text content, not universal proficiency or precisely located classrooms. |
| Printing | Hyakumantō texts, Sydney Gazette, Cherokee Phoenix | The Japanese printing matrix is not resolved by the selected capability; Cherokee script development is separate from press technology. |
| Paper | Paper in Hyakumantō scrolls and the Sydney mill episode of 1818 | Paper use does not confer papermaking. A mill advertisement alone does not measure successful output or later operation. |
| Writing | Sydney Gazette and Cherokee Phoenix | Dated written records; neither the beginning of local knowledge nor representative literacy. |

Sources and locators are in `technology-dispersal.json` and in clickable viewer
details. The potato connection from Andean context to Spain is a cited schematic
introduction, not a surveyed voyage or a claim of cultivation along its path.
The vicinity envelopes are original modelling hypotheses around source/context
indices, not fields, ancient catchments, calibrated probabilities or borders.

## Annual statistical evidence

The retained input contains **87,250 numerical country/year values** in eleven
reviewed series: four crop outputs, five broadly reported live-animal stocks,
a limited horse context, and a selected steel-country comparison. Of these,
86,400 values are positive and 850 are zero. Missing years stay missing.

Crop and livestock data cover available years from **1961–2024**. They come from
[FAO, processed by Our World in Data](https://ourworldindata.org/grapher/live-farmed-animals):
[potatoes](https://ourworldindata.org/grapher/potato-production),
[maize](https://ourworldindata.org/grapher/maize-production),
[rice](https://ourworldindata.org/grapher/rice-production) and
[wheat](https://ourworldindata.org/grapher/wheat-production). The live-animal table
provides distinct cattle, sheep, goat, pig and chicken columns. These are stocks,
not annual slaughter counts. Aggregate rice statistics do not identify African
rice independently; poultry aggregates do not establish chicken stocks.

Horse context comes from the
[long-run livestock summary](https://ourworldindata.org/grapher/livestock-counts),
which supplies only three countries for this selection. It is deliberately not
described as a full global horse inventory. Provider redirects that returned
slaughter data were rejected as stock evidence.

Nine selected producing countries—China, India, United States, Japan, Germany,
Brazil, South Africa, Australia and United Kingdom—have 2025 crude-steel
observations from [World Steel in Figures 2026](https://worldsteel.org/data/world-steel-in-figures/world-steel-in-figures-2026/).
This is a bounded comparison, not all producers or proof of any named process
at every factory.

Source values may include provider estimates and revisions; the selected CSVs
do not retain all original FAOSTAT status flags. No confidence percentages are
invented. Annual positive output establishes reporting-year activity, not
operation on every selected day. A first reported year—particularly 1961 at the
series boundary—is not a first arrival or domestication date.

## How the map represents these reports

The reviewed numerical input is dictionary-encoded by species and country.
Consecutive reporting years with the same positive capability/source set are
compacted into **321 activity phases**: 312 farming phases and nine steel
observations. Every represented year has an underlying positive report. Missing
or zero years break a phase; they do not prove permanent absence or closure.

Country geometry uses a shared, pinned Natural Earth v5.1.2 index, matched by
`ISO_A3_EH`. France uses a metropolitan clip. This generalised present-day index
is not a reconstruction of historical/statistical borders, a land-use mask or
the location of farms and factories. Country/territory mismatches are explicit
gaps: 9,164 positive country/species/year observations lack a matching scope in
this coarse index. The omission list is retained in `pipeline/production-report.json`.
Current-year examples below count matched reporting areas, not farms:

| Component | Matched 2024 reporting areas |
| --- | ---: |
| Potatoes | 145 |
| Rice, species not distinguished | 113 |
| Chickens | 154 |
| Cattle | 154 |
| Goats | 150 |
| Sheep | 149 |
| Pigs | 137 |
| Horses, limited summary | 3 |

Historical presence is retained separately from activity endpoints. In a
historical component view, a country uses its latest applicable positive phase;
in the activity view it must have a phase covering the chosen reporting period.
Earlier capabilities are not silently transferred to another species or process.

Some source points lie on islands absent from the coarse land mask. La Gomera
retains its original coordinates and marker, with an empty land-cell target and
an explicit `outside-land-mask` status. No mainland substitute is invented.

## Closures and storage

Port Talbot's record indexes the Abbey Works era from fully operational status
in 1953 through the last documented legacy iron/steelmaking day, **30 September
2024**. Its activity end is exclusive at 1 October. The era does not assert
uninterrupted daily output. Rolling, finishing, imports, other UK plants and a
proposed electric-arc restart are separate facts. Workington's 1974 converter
retirement is likewise process-specific. Its later Sheffield museum display is
not its manufacturing provenance. Both retain historical evidence after ending.

The published production sidecar is **14,299 bytes compressed**, expanding to
456,793 bytes of metadata. The numerical input and country geometry remain
offline build inputs; the viewer reuses existing S2 geometry and shared cell
memberships. It does not ship a world map for every day, year or species.
The complete atlas remains below its 15 MB published-byte budget.

The current ledger contains 755 claims and 386 shared memberships: 118 direct
observations, 37 polity hypotheses, 448 regional records, 13 local-contact
scenarios, one relocation connector, one trade-network scenario and two
catchment experiments, plus 135 evolving connected-land access scenarios.
The 448 regional records include the 321 statistical
phases. No annual report creates a new archaeological seed or recursive spread.

## Earlier potato and chicken availability — 12 December 2026

Review found that the first pass combined small milestone vicinities with broad
annual reports starting in 1961. That made historical availability look much
more local than the cited regional adoption histories support. Adding isolated
milestones alone would leave the same problem.

The default model now includes **41 additional regional availability hypotheses**:
26 for potatoes and 15 for domestic chickens. Examples include Irish potatoes
by 1700, Highland Scotland by 1775, southwest China by 1800, northern European
adoption by 1815, and eastern North American availability by 1845. Earlier,
smaller phases remain visible before those broader phases begin. Chicken
scenarios include Iron Age southern Britain, central Europe and France;
later northern establishment; selected Asian regions; the Nile corridor,
northern Ethiopian highlands, medieval Atlantic Morocco and Madagascar.

The new references are Nunn and Qian's historical adoption appendix, FAO's
2008 diffusion synthesis, Best and colleagues' 2022 revised chicken chronology,
the Irish Potato Federation history and Canada's archived potato history.
Peters and colleagues' existing chicken synthesis also supports the new regions.
Every region links its source and explains the choice of date and footprint.
These sources distinguish initial introductions from subsequent regional adoption.
Some scenario dates, including 1820 Japan and 1830 Aotearoa, are explicitly
rounded model choices after the cited period, not newly discovered arrival dates.

These are original schematic envelopes, sometimes clipped to generalised
modern geographic outlines. They are **not published archaeological distribution
maps, historical borders, environmental suitability models or calibrated
probabilities**. A connected regional availability hypothesis does not mean
every settlement grew potatoes or bred chickens. Intersecting S2 cells can extend
beyond a footprint. Early chicken presence also does not establish dietary use.

The regions appear only in the model's cumulative availability view. They add
no invented observations, annual activity intervals, recursive seeds or automatic
continent-wide spread. Evidence-only and documented-activity filters retain their
separate meanings. The annual statistics are unchanged and are not backdated.
This pass improves selected early regional gaps; pre-statistical coverage remains
incomplete, especially African potato adoption, American chicken dispersal,
additional Andean geography outside the named envelopes and wider Asian coverage.
Those gaps remain research work in `hynt-2ed`, not claims of historical absence.

### Follow-up review at 1746 CE

The first regional pass still relied too heavily on later staple-adoption dates.
A second review adds 12 potato availability envelopes before 1746: mainland
Spain and Galicia; England/Wales and the Scottish Lowlands; German-speaking
central European and Italian garden networks; staged Dutch diffusion; the
southeast Chinese coastal network; an uncertain western Yunnan reconstruction;
and separate northern/central Andean cultivated regions. Earlier availability
can include gardens and exchange long before large-scale field adoption.

Five further references are linked in the records: Rebecca Earle (2017), Ellen
Messer's Cambridge food-history chapter, Hortensio Sobrado Correa's Galician
research, Zhang Jian's Chinese crop-history account and Zhu and colleagues'
2021 Yunnan reconstruction. These are white-potato contexts; maize, sweet potato
and wild-potato ranges do not establish cultivated white-potato presence.

The Spain envelope is a mainland circulation hypothesis by 1740, supported by
regional accounts; it does not paint the overseas Spanish Empire from one
Seville record. China has a coast-shaped exchange envelope by 1725 rather than
an all-China cultivation claim. A western Yunnan scenario is labelled uncertain
and uses a rounded date after the proposed post-1615 entry; it does not establish
the timing of later central/northeastern Yunnan expansion. The Andean envelopes
use a conservative 1600 scenario after sixteenth-century cultivated-crop accounts,
not a claim that indigenous cultivation began then. Welsh reach is an explicit
extension of connected English markets, not a newly discovered Welsh field date.

Rounded dates and filled intermediate areas remain model assumptions. All new
records are excluded from evidence-only and documented-activity views; no point
attestations, annual production histories or automatic diffusion speeds change.

## Reproduce and review

```powershell
python -m pipeline.production_import --output test-results/production-recheck.json
python -m pipeline.production
python -m pipeline.technologies
python -m pipeline.spread
python -m pipeline.report_figures --write
```

The optional importer reads checksum-pinned CSV/metadata caches under ignored
`pipeline/raw/production/`; `--fetch` retrieves missing public inputs and rejects
changed responses. The normal offline build uses the reviewed normalized data.
`pipeline.technologies` rebuilds the derived phases automatically. Its ordinary
JSON manifest references the compressed production sidecar with byte count,
SHA-256 and record count. Browser and Python readers hydrate the same evidence;
partial/corrupt downloads are rejected. Published phase membership and the
activity implementation participate in spread provenance.

The normalized import reproduced byte-for-byte with SHA-256
`65f1e8cc7d2c615ec51d6ee2ac73a096aaf8395f78e83b7ba7ea9ea9175cece8`.
Source terms and transformations are in [pipeline/LICENCES.md](pipeline/LICENCES.md).
Behaviour checks are documented in [tests/BEHAVIOURS.md](tests/BEHAVIOURS.md);
final local results are in [verification.md](verification.md).

Beads tracks the implemented pass as `hynt-b5b`, `hynt-ywy`, `hynt-jbn` and
`hynt-urt`. Follow-ups: `hynt-2ed` for earlier establishment evidence,
`hynt-1yl` for horse/camelid/territory coverage and `hynt-72p` for finer farm
geography and additional dated industrial histories. These are coverage limits,
not evidence that missing places lacked the crop, animal or knowledge.
