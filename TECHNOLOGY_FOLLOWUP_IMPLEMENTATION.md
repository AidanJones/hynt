# Technology research and model follow-ups — 8 December 2026

## Regional evidence (`hynt-1fk`)

Added five cited records: the eighteenth-century Timbuktu arithmetic primer (Library of Congress), Sulbasutra geometry (St Andrews MacTutor), the Lumbini inscription (UNESCO), Maya calculation in the surviving Dresden Codex (SLUB), and Engaruka irrigation/cultivation (Lang and Stump, 2017). This first pass brought the catalogue to 48 observations; the component pass below brought it to 51, before the later additions documented at the end. Four explicit regional contact hypotheses start after their source's latest possible day; the abandoned Engaruka landscape receives no persistent regional coverage model.

The Maya codex uses its institution's broad 1300–1521 object envelope, not older astronomical base dates or its modern Dresden collection location. Sulbasutra authors' locations remain unknown; the map anchor is a regional index. New uncertain-provenance anchors explicitly disable polity inference, rather than promoting a convenient display point into territorial evidence. These are researched additions, not globally earliest claims or complete regional histories.

Follow-up `hynt-rdp` covers specialist African/American expansion and disputed South Asian manuscript dating. The revised Bakhshali material-dating literature requires separate review; the old claim that bark dates establish the date of written zero has not been imported.

## Regional institutional availability (`hynt-omg`)

Six regional records now supersede a generic benchmark in their detail panels: maths and written-language curricular provision in England (all-year-group English/maths implementation September 2016), India (NCERT 2005 framework) and South Africa (foundation-phase CAPS January 2012). Natural Earth v5.1.2 outlines correctly separate England from Wales; raw source hashes, selection fields and public-domain attribution are pinned in `modern-regions-provenance.json`. School policies establish institutional provision, not universal attendance, mastery or a first historical arrival. Documents are retained as institutional history, not a claim their original rules remain current.

Activation respects month precision and conservatively waits for its final day; year-only publication dates wait for year-end. Specific regional documentation is shown ahead of generic world-land assumptions and remains available in evidence-only coverage mode. A copied date does not sharpen a source's precision. The requested broad modern view is retained as an explicitly lower-specificity fallback outside researched jurisdictions, rather than turning other countries blank. The bounded `hynt-dn6` pass below continues earlier school and industrial timelines; comprehensive replacement of that fallback remains research work.

## Welsh catchment and river pilot (`hynt-dkm`)

Seven NRW WFD Cycle 2 catchments and their river geometries are pinned under OGL v3.0, with raw response/subset hashes, WFS query, source IDs, downstream `ds_wbid` joins and the prescribed NRW/OS attribution. Llyn Fawr's archaeological grid SN 917 035 was checked against the existing approximate anchor: both lie in the present Neath catchment. No arbitrary move into the Rhondda was made. Two Rhondda catchments act as cross-divide controls; source downstream links never connect them to the seed network. Missing tidal/external receivers stop the graph. No passes or overseas links are invented.

The new iron-object scenario uses the same S2/basin-fragment engine as Philadelphia, with a local 10 weighted-km parameter and an equal-area EPSG:6933 fraction calculation. It never creates smithing or smelting. Dashed river linework is explicitly current geographic context, not a historical itinerary. Reservoir creation, altered channels and the uncertain depositional anchor prevent calling this an Iron Age hydrological reconstruction. Both data sources and attribution are accessible from the area details; source IDs and full original geometry remain in the curated subset. The source is present-day environmental reporting data, not archaeological contact evidence.

Follow-up `hynt-dpa` covers historical Welsh waterways, passes and additional regions.

Visual review identified `hynt-jrc`: local footprints were small at the overview zoom limit and competed with coarse cell shading. The local inspection view below addresses this usability gap.

## Terrain sensitivity (`hynt-hc7`)

`python -m pipeline.terrain_sensitivity` now compares both real pilots at S2 levels 11/12/13, four budgets (5/10/15/30 weighted km), and three upstream factors (1/1.5/2): 72 parameter combinations. It also tests eight 500 m seed offsets and two explicitly synthetic downstream-link removals. Full source hashes and outcomes are in `benchmarks/terrain-sensitivity.json`; [the report](TERRAIN_SENSITIVITY.md) gives area ranges. These are sensitivity ranges, not confidence intervals or measured historical speeds. The small pilot is not a probability model.

This analysis intentionally does **not** turn present river geometry into historical truth or tune parameters to produce an attractive map. Empirical historical calibration requires independent transport/production evidence. A removed source link is a counterfactual sensitivity test, not an assertion that a dam or divide existed then. Region/cell intersection now parses each source geometry once and queries a spatial index, reducing repeated large-polygon work while preserving memberships.

Follow-up `hynt-q7n` covers empirical calibration against independent dated evidence.

## Mechanism research and dated connections (`hynt-235`)

The farming explorer now exposes a cited comparison of Fort's European Neolithic demographic/cultural models, including their distinct published ranges and geographical limits. These are model outputs compared with archaeological evidence, **not calibrated local radii**; a validator marks this catalogue `comparison-only`, so these rates are not applied to other technologies. A historical arrival predictor would require a separately validated dataset and model.

Removed local circles around the Middle East/Britain representative farming anchors: neither is a located farm or a known origin for a distance buffer. Rittenhouse's generic 10 km circle is replaced with a small schematic envelope for its documented Germantown/Philadelphia supply regions, with no claimed transport speed or surveyed distribution boundary. A source-linked Korea–Japan papermaking connection becomes available only after the recipient's date window; the traditional craft-teaching report creates no physical itinerary or corridor. The actual sea route remains unknown. Other illustrative cases retain that label, rather than being relabelled calibrated. Follow-up `hynt-o5l` covers held-out arrival validation and specialist data import.

## Component review (`hynt-4bp`)

Added explicit wheat/barley, maize, squash and four livestock components where existing sources name them. Generic farming records retain unknown crop/species detail. Altar geometry, calendar calculation, numerical accounting and surveying are distinguished within mathematics. Component definitions now express parent relationships, and validation rejects a fine component without its broader category; regional seed hypotheses inherit only the seed's documented components.

Added Jamshedpur blast-furnace iron (1911) and steel production (16 February 1912), separately sourced plant milestones. Conflicting company accounts give different December furnace days, so that event retains **year precision**. These are not claims of the first steel or iron in India. Plant records disable polity-wide manufacturing inference and have only small, labelled facility-vicinity hypotheses. The Diamond Sutra (868) adds woodblock-print evidence at its Dunhuang provenance context; it grants neither movable type nor press operation and does not locate the original workshop. The printing package is therefore now named **Printing technologies**.

At the end of those six passes, the catalogue had 51 observations and three cited connections. Further process-specific archaeology and cross-package object relationships are tracked by `hynt-svz`; unknown production provenance remains unknown rather than being filled by a component label.

Final visual review corrected the component strip to show the selected component instead of the entire package's manufacturing list. Help text now distinguishes source-bounded contact, current catchment pilots and hypothetical relocation, rather than describing every scenario as a 100 km circle. Event-date qualifiers are independent of approximate location anchors.

## Local catchment inspection (`hynt-jrc`)

Open a catchment hypothesis and choose **Inspect this contact area**. The map fits the footprint, hides coarse regional cells, and turns off competing overlays on entry. Local zoom reaches 11; ordinary links retain their zoom-7 limit. The selected footprint and present-day river context remain clickable, opening the seed evidence, sources and limits. The caption explicitly says that zoom does not improve historical precision.

**Exit local view** restores the previous camera and overlays during the same session. Shared links preserve the claim and camera using `inspect=basin:…`; after a reload, exit keeps the current centre and returns to overview zoom. An unavailable claim, incompatible selection, or date outside its lifetime exits safely. This supports the two reviewed terrain pilots; it does not reconstruct historical waterways. Desktop/mobile checks cover both pilots, real map clicks, link reloads and unavailable claims.

## Further school and production timelines (`hynt-dn6`)

Two New Zealand principal-island records add arithmetic and writing provision. [NZ History](https://nzhistory.govt.nz/page/education-act-1877) documents the curriculum and its unequal scope; [section 2 of the Act](https://www.legislation.govt.nz/act/public/1877/21/en/latest/) fixes general commencement at **1 January 1878**, after its November 1877 passage. The clipped Natural Earth v5.1.2 outline has pinned provenance and excludes colonial Pacific dependencies. Compulsory provision targeted Pākehā children; Māori attendance under this Act was optional. Shading means documented provision, not first arrival, equal access or proficiency. Arithmetic does not imply algebra or geometry.

Added Juan Pablos's Mexico City printing workshop in **1539**, sourced to [Mexico's cultural heritage register](https://sic.cultura.gob.mx/ficha.php?table=centro_cultural&table_id=1679), and the Culhuacán paper mill's **1580 documentary benchmark**, sourced to [INAH](https://www.inah.gob.mx/index.php/foto-del-dia/el-primer-molino-de-papel-de-america) and its [site museum](https://www.exconventodeculhuacan.inah.gob.mx/consulta/sala4.php?id_contenido=MTU%3D). The mill's installation date remains unknown. Both observations have small, explicitly schematic facility-vicinity assumptions after their latest source day and cannot seed polity-wide manufacture. Retention records historical presence, not uninterrupted operation. Neither supersedes Indigenous writing or bark-paper traditions.

That bounded pass brought the catalogue to **53 observations, 63 coverage records and three connections**. The worldwide 2021 availability fallback remains a labelled assumption outside researched scopes. Earlier school systems, local access and additional production histories require further source-by-source research.

## Process evidence and shared objects (`hynt-svz`) — 9 December 2026

Iron filters now separate **bloomery smelting**, **crucible steel production** and **cast-iron objects**. Tell Hammeh's existing smelting record gains the bloomery classification, supported by [Blakelock et al. (2009)](https://doi.org/10.1016/j.jas.2009.03.032). [Feuerbach, Merkel and Griffiths](https://doi.org/10.1557/PROC-462-105) document a Merv crucible-steel workshop in the ninth–early tenth centuries. The atlas selects an explicitly broad 800–949 CE envelope; its small vicinity hypothesis waits for the latest source day and grants steelmaking, not ore smelting. Neither date nor footprint claims first invention or uninterrupted production.

[Han and Chen's metallographic study](https://archaeology.pku.edu.cn/2013Casting-iron-in-ancient-China.pdf), pp. 169–170, identifies a Xinzheng thin plate as cast iron around the fifth century BCE. This is material evidence at a find context, with no local casting or smelting capability and no polity-wide inference. The paper's earlier fragments have intentionality caveats; they are not silently promoted into evidence of established casting workshops.

The [Diamond Sutra catalogue](https://idp.bl.uk/collection/51FDAEAFB4A24E2E9981692A98130BC8/) supports separate observations of woodblock printing, paper use and written recording in the same scroll. Its detail panel offers **View …** links between those observations. All retain year precision and Dunhuang provenance context; the production location and arrival date there remain unresolved. Paper use grants no papermaking capability. The relationship creates no transmission line, new regional footprint or inferred seed.

`technology-context.json` stores shared-object descriptions and research-only reviews. Attestations reference an `object_id`; their package capabilities stay independent. Validation requires known objects/sources, distinct package observations and matching date envelopes, including day precision. The new metadata is additive to the existing catalogue format; spread claims still use the unchanged sparse ledger. More production sites and specimen groups are tracked by `hynt-8q9`.

## Regional evidence and manuscript review (`hynt-rdp`) — 9 December 2026

Added three bounded observations:

- Sixth-century smelting contexts in Rwanda/Burundi, following [Craddock et al. (2007)](https://hmsjournal.org/index.php/home/article/download/218/212), p. 2. The 500–599 CE context and approximate regional index do not date the origin of African ironworking or identify a surveyed furnace position.
- Pearl-millet cultivation at Birimi, following [D'Andrea and Casey (2002)](https://doi.org/10.1023/A:1016518919072) and [Kay et al. (2019)](https://doi.org/10.1007/s10963-019-09131-2). The broad 2100–1400 BCE Kintampo context is not an individual grain's radiocarbon interval or a first-domestication date. No wheat, barley, maize or livestock capability is inferred.
- San Bartolo's **7 Deer calendar notation**, following [Stuart et al. (2022)](https://doi.org/10.1126/sciadv.abl9290). The sealed context supplies the 300–200 BCE envelope. A calendar sign does not establish geometry or algebra, and an older calendar base date is not the object's date. This fragment is not conflated with the site's separately catalogued writing fragments.

All three disable polity inference. That pass brought the catalogue to **60 observations, 64 coverage records, one shared-object group and one research-only review**. The three cited transmissions were unchanged.

In **Mathematics → Dating and provenance reviews**, the Bakhshālī panel compares [Oxford's 2024 report](https://ora.ox.ac.uk/objects/uuid%3A5a6d1dd7-f20c-4209-adb6-33849f5b08f4/files/snp193c210) with [Plofker et al. (2017)](https://pdfs.semanticscholar.org/9941/d738cf37f0f8637f4cae2a77194e38d36ff6.pdf). Folio 16's repeated bark result is **901–1032 CE**. The material phase has separate start (799–892) and end (900–1102) ranges; these are not a copying interval. The panel also labels the superseded 2017 bark result and the separate tentative manuscript/commentary assessments. No ink was sampled. The review creates no marker, journey date, capability or spread claim and remains available independently of the selected map date. Further dating and provenance work is tracked by `hynt-re3`.

## Earlier school frameworks and observed learning (`hynt-2c5`) — 9 December 2026

Metropolitan France now has separate milestones for the [28 March 1882 law](https://www.education.gouv.fr/sites/default/files/imported_files/document/loi_sur_l_enseignement_primaire_obligatoire_du_28_mars_1882_569032.pdf) on reading/writing provision and the **27 July 1882** elementary mathematics study plan discussed by [Renaud d'Enfert](https://culturemath.ens.fr/sites/default/files/2020-03/dEnfert_inventer.pdf), pp. 4–5. The latter supports calculation and geometry; it grants no algebra capability. These are document dates, not simultaneous classroom starts or first arrival of the subjects. The law allowed family/private instruction and recognised inadequate school premises; it is not an attendance or proficiency survey.

Both records use the reviewed 1882 metropolitan outline, including Corsica and excluding Alsace-Lorraine and colonial territories. `historical-institutional-regions.json` records Cliopatria revision, source feature ID/checksum, source transformations and clipping bounds. Run `python -m pipeline.institutional_regions` to reproduce the outline and refresh the two linked curated geometries before rebuilding technologies and spread. Tests check Paris/Corsica containment, Strasbourg/Metz/Algiers exclusion, source provenance and rejection of missing, inactive or empty selections. Coarse display cells can straddle borders. Retention preserves the documented historical scope; it does not extend the original law into later acquisitions.

Added **1816** reading/writing instruction at Rangihoua from [Te Ara's education history](https://teara.govt.nz/en/maori-education-matauranga/page-2), plus the **1820s** learner context for [Rangitawhiro's copy book](https://teara.govt.nz/en/document/34871/rangitawhiros-copy-book). These local observations precede the 1878 policy benchmark without claiming the beginning of Māori knowledge or universal access. A small, explicitly schematic writing-contact vicinity begins only after the copy-book context's latest possible day, 31 December 1829. It does not shade all New Zealand, infer arithmetic or seed a polity. The source history of the [separate native-school system](https://teara.govt.nz/en/maori-education-matauranga/page-3) remains distinct from both earlier learning and the 1878 framework. School opening, learner practice, statutory provision and measured proficiency are different evidence.

The catalogue now has **62 observations and 67 coverage records**, with unchanged shared-object, research-review and transmission counts. The writing journey includes the new observations and verifies its endpoint/share round trip without hardcoding a catalogue count or final year. Further local implementation and access research is tracked by `hynt-osz`.
