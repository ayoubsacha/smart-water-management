# Agricultural irrigation digital twin - dataset evidence catalog

**Research and local verification date:** 26 December 2026. Geographic priority: Morocco, Mediterranean Europe, then explicitly comparable regions. This is a data acquisition report, not a claim that a fully instrumented irrigation network has been obtained.

## Executive assessment

Three original public data assets were successfully retrieved and inspected: a Spanish EPANET irrigation-network model, a large Italian field IoT archive, and a Moroccan modeled irrigation raster. **No retrieved dataset contains real, co-located pipe topology, hydraulic pressure/flow observations, irrigation deliveries and confirmed leak/repair history.** In particular, there are no observed leak labels or actual paired inlet/outlet meters in the delivered data. The source leads below are separate, not interchangeable networks.

### Ranked shortlist

| Rank | Evidence and source | Why it matters | Availability |
|---:|---|---|---|
| 1 | [Balerma](https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-Balerma.html), Almeria, Spain | Genuine agricultural-origin pressurized engineering model; sufficient topology for a first hydraulic simulator | Downloaded and locally checked |
| 2 | [Arnesano field data v2](https://doi.org/10.17632/c837v6p8ph.2), Lecce, Italy | Real field sensor and actuator streams, five sectors; demand reconstructed from irrigation events | Complete original archive downloaded and 11 CSVs extracted |
| 3 | [DENORI](https://www.uloyola.es/en/research-transfer/projects/denori), Huelva, Spain | Best lead for co-located real irrigation pressure, flow and water-loss research | Project verified; raw data not public/located |
| 4 | [Doukkala FEST irrigation models](https://zenodo.org/records/13811232), Morocco | Direct Moroccan agricultural demand context; spatial estimate | One 2017 GeoTIFF retrieved, 17 other files not retrieved |
| 5 | [CEDEX station 4404](https://ceh.cedex.es/anuarioaforos/afo/canal-datos.asp?ref_ceh=4404), Ciudad Real, Spain | Observed canal height and flow history; useful for real conveyance monitoring | Actual browser export inspected, but file transfer failed |
| 6 | [DiTEC-WDN Balerma](https://huggingface.co/datasets/rugds/ditec-wdn/tree/main/balerma_100GB_1Y) | Synthetic hydraulic runs from Balerma model family; useful for normal-state simulation/ML | Public source listing; not downloaded; substantially exceeds local storage |
| 7 | [ORMVAD Doukkala](https://www.ormvad.com/amenagement-plaines-doukkala.html) | Best Moroccan institutional access prospect for a locally grounded twin | Public infrastructure descriptions; request real operational records |
| 8 | [SAIH Ebro](https://www.chebro.es/eu/datos-historicos) and [Canal del Zujar](https://helvia.uco.es/bitstream/handle/10396/31882/T2_Gonzalez%20et%20al.2019_ForecastIrrigationEvent_completo.pdf?isAllowed=y&sequence=1) | Real canal flows / hourly hydrant demand studied | Portal registration or research-team request; no locally verified data |

## A. Best hydraulic network: Balerma

**Location:** the benchmark is adapted from the Sol-Poniente irrigation district in Almeria, southern Spain. The area is semi-arid Mediterranean, relevant for pressure irrigation in coastal Morocco. Balerma is an agricultural-derived design benchmark, **not a live SCADA snapshot or surveyed GIS**. Source: [WaterBenchmarkHub](https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-Balerma.html), [original reference model](https://uknowledge.uky.edu/wdst_international/2/), Dandy, Reca and Martinez (2006), [research DOI](https://doi.org/10.1029/2005WR004383). Benchmark source specifies CC BY-NC 4.0; retain attribution and noncommercial restriction.

- Local file: `network_models/Balerma.inp` (137,640 bytes). Original SHA-256 is in `sources/local_audit.json`.
- 443 junctions, 4 constant-head reservoirs, 454 pipes, 447 schematic coordinate entries and 443 separate demand entries. Pipe end references, demand references and coordinate presence were checked; none missing.
- Pipe length: 23-2,500 m; total 100,262.6 m. Diameters 113-452.2 mm; Darcy-Weisbach roughness 0.0025 mm as encoded. Junction elevations 1.2-104 m, reservoir heads 112-127 m. Units L/s, pressure head m; no pipe material field. Base nodal demands 0-5.55 L/s, sum 2,453.1 L/s before the configured multiplier of 0.45 (model aggregate about 1,103.895 L/s).
- Zero pumps, valves or tanks in the original model; reservoirs have fixed head, so variable storage levels and pumping optimization cannot be inferred from it. Coordinates are schematic, not reliable longitude/latitude. Duration is zero (steady-state); no observed temporal demand patterns or measured pressures.
- Adequate for topology inspection and EPANET modeling. Connectivity references checked, not an executed EPANET hydraulic solver validation: actual convergence remains to be tested by the team. Extend to explicitly simulated daily profiles, pumps or tanks only as a separate model variant; never claim those are real installations.

**DiTEC-WDN:** the [Balerma folder](https://huggingface.co/datasets/rugds/ditec-wdn/tree/main/balerma_100GB_1Y) is reported at approximately 162 GB on the public listing, with large individual shards (e.g. demand about 1 GB, flow about 466 MB). Dataset DOI [10.57967/hf/6341](https://doi.org/10.57967/hf/6341), [publication](https://www.nature.com/articles/s41597-025-06026-0). CC BY 4.0. Synthetic hydraulic scenarios, not operational data; the paper does not present these as confirmed leak or pipe-break histories. The model family is Balerma, but exact inputs/IDs and time indexing must be checked before integrating. Do not download the entire folder blindly: retrieve only compatible pressure/flow/demand shards, retain originals, and inspect schema before converting to CSV. None were retrieved in this run.

## B/C/G. Best real field IoT: Arnesano agricultural farm

[Adamo et al., Mendeley Data v2, DOI 10.17632/c837v6p8ph.2](https://data.mendeley.com/datasets/c837v6p8ph/2), CC BY 4.0. [Original ZIP](https://data.mendeley.com/public-api/zip/c837v6p8ph/download/2). Arnesano, Lecce, Apulia, Italy (40.349306 N, 18.081556 E per documentation), a Mediterranean agricultural site with hot and dry summers. Five independently controlled irrigation zones: two open-field tomato sectors, potted tomato, zucchini, blueberry. The field setup is valve-controlled irrigation, but the archive does not establish the full hydraulic network or pipes, pressures or measured discharge.

### Directly useful files

- `sensor_data/arnesano/MEASUREMENT_all.csv` is the direct platform measurement export, 486,894 rows from 2025-02-10 12:31:09 to 2025-09-26 16:31:40, timestamps naive Europe/Rome. Sensor IDs distinguish air temperature (deg C), relative humidity (%), soil moisture (relative probe output %), EC (uS/cm) and pH. `unit_of_measure` is empty for all 486,894 rows; soil moisture is in `humidity_percentage` for 55,272 rows; `uncalibrated_value` absent in 55,272. Do not fill all missing cells indiscriminately: some columns are inapplicable to certain sensors. Raw sampling is irregular and varies by device.
- `sensor_data/arnesano/raw_actuators.csv`: 3,055,944 records 2025-02-17 15:45 to 2025-10-13 12:22. It contains time, state code A/C, IoT node, channel, `is_raw`, and open 0/1. **584,717 records are marked raw and 2,471,227 are inferred states.** Use raw physical transitions preferentially and keep origin flags through streaming and modeling. No empty fields detected; the platform uses some literal placeholder encodings.
- Five `irrigation_demand/arnesano/dataset_zone_X.csv`: 33,259 rows each, 10-minute grid from 2025-02-09 to 2025-09-27. Combine field soil/crop telemetry, ERA5 weather covariates, irrigation duration minutes and estimated liters. **`weather_pressure` is atmospheric pressure (hPa), not pipe pressure. `liters_total` is derived, not a meter observation.** The merged source uses nominal 1.1 L/min for most zones and 0.4 L/min for zone 5. Sensor dropouts and missing rows/fields are real limitations. Use raw measurement and valve data as independent provenance, not as additional independent observations on top of their derived products.
- Four `preprocessed` files are optional forecasting feature tables; they include future targets/volumes, so using them as contemporaneous inputs can cause target leakage. Filtering creates gaps, so index shifts that were intended to represent an elapsed time may not do so. Zone 5 volume calculations use the generic 1.1 L/min rather than 0.4 L/min. Prefer merged sector tables for water estimation and recompute causal features; do not claim the derived estimates accurately reflect meter delivery.

### Original archive, small-file exceptions, and quality

The untouched source ZIP contains 23 CSVs across raw, processed and forecasting layers. The 6,034,225-row minute-level `raw_measurements.csv` (486,672 raw / 5,547,553 carried-forward or inferred) is an overlapping representation. Seven per-sensor exports are subsets of `MEASUREMENT_all.csv`. They are preserved **only inside the original archive**, not redundantly extracted. The independent small-file exceptions below are documented and intentionally not extracted as delivered CSVs:

| Member | Rows | Purpose |
|---|---:|---|
| `raw_nominal_flow_rates.csv` | 10 | Nominal capacity by valve/channel; needed for estimated delivery |
| `sector_statistics_report.csv` | 5 | Five-sector summary |
| `final_irrigation_events.csv` | 789 | Reconstructed irrigation and fertigation events; not leak/rupture records |
| `dataset_zone_3_preprocessed.csv` | 1,118 | Filtered forecasting features, insufficient for the minimum |

Original documentation is in `sources/arnesano_documentation/`; the upstream README may contain stale version references, so use DOI v2 for attribution. The audit lists all member headers, actual counts excluding headers, local timestamp min/max, empty cells, device counts, `is_raw` counts, and file hashes. Eleven delivered CSVs were checked for exact duplicate records by disk-bucket processing; none were removed. No synthetic or duplicated records were added by this collection. Source-provided inferred observations are kept and clearly labeled. Exact duplicate checks do not imply unique real-world events: repeated machine states and overlapping derivations are inherent in the source.

## C/G. Moroccan geographic and agricultural context: Doukkala

[Chiara Corbari, Zenodo record 13811232](https://zenodo.org/records/13811232), CC BY 4.0. The source describes modeled irrigation in Doukkala, 2017-2022, with the FEST-EWB approach and alternative inputs. This is a directly relevant semi-arid coastal Moroccan agricultural plain. Original collection lists 18 GeoTIFFs (about 583.2 MB); here only `festfao_irr_2017.tif` was retrieved. The browser did not complete other file transfers during allowed collection time.

- Local `irrigation_demand/doukkala/festfao_irr_2017.tif` (28,018,094 bytes). MD5 b05541cc539ee0381a2f2a7482361ff9 matches publisher checksum. Single-band 2,744 x 1,838, 5,043,472 raster cells, float64, PackBits, 30 m pixel spacing, UTM zone 29N (EPSG:32629). Upper-left tie point at 504405, 3646215. Locally decoded pixel values include 1,122,845 zero values, minimum -9999, max 2667.852; no formal NoData tag, so likely sentinel -9999 must be masked before calculations and confirmed from methodology. Pixel units and exact temporal aggregation are not explicit in the TIFF metadata. Do not assume a daily pixel time series or a measured farmer delivery.
- [ORMVAD description](https://www.ormvad.com/amenagement-plaines-doukkala.html) identifies approximately 96,000 ha of equipped Bas Service (61,000 ha) and Haut Service (35,000 ha). [Bas Service description](https://ormvad.com/perimetre-bas-service.html). The source district name is geographically related to the raster, but precise asset links, date overlap, inlet/outlet metering and operational SCADA remain unknown. The raster is demand/spatial context only, not a water network graph or leak history.

## Other high-priority sources and access limitations

| Source | Evidence and reason to pursue | Exact constraint / next action |
|---|---|---|
| [DENORI, Universidad Loyola](https://www.uloyola.es/en/research-transfer/projects/denori), [AKIS project](https://akisplataforma.es/en/node/104920), [2025 conference abstracts](https://agri.brias.be/wp-content/uploads/2025/09/Agri2025-Book-of-abstract.pdf#page=67) | Huelva citrus irrigation project; pressure readings upstream/downstream of pressure regulation, discharge/volume, leak identification work. Mediterranean dry-summer agriculture. | No downloadable raw pressure/flow archive, verified model or confirmed historical leak register found. Ask project team at jmanzano@uloyola.es for pseudonymized field data, timed incidents, model and identifiers. No contact sent. |
| [CEDEX canal 4404](https://ceh.cedex.es/anuarioaforos/afo/canal-datos.asp?ref_ceh=4404) | Canal de riego near Becea, Gasset reservoir, Fernan Caballero, Ciudad Real, Guadiana, dry-summer continental Mediterranean. Site describes 28 years of data within hydrologic years 1969-2019; gaps. The browser showed daily station/date/height(m)/discharge(m3/s), -100.000 missing sentinel. | [Download form](https://ceh.cedex.es/anuarioaforos/afo/canal-datos_descarga.asp?ref_ceh=4404): select range and `Alturas y caudales medios diarios`. Browser export opened, but local transfer could not be verified; zero delivered rows, no CSV falsely included. Verify terms, filter missing codes, count valid daily rows. No paired outlets or pipe pressure. |
| [SAIH Ebro historical data](https://www.chebro.es/eu/datos-historicos), [FAQ](https://www.chebro.es/eu/web/guest/preguntas-frecuentes), [study](https://www.mdpi.com/2072-4292/16/7/1116), [additional study](https://www.sciencedirect.com/science/article/pii/S0378377424001082) | Irrigation canal inlet discharge in Ebro agricultural districts, including Urgell and Algerri-Balaguer (E271); 2017-19 used in work. Semi-arid Ebro plain. | Historic download requires registration according to FAQ. Aggregate estimated losses are not leak labels. Request synchronized inlet/outlet records and topology. |
| [Canal del Zujar Sector II research](https://helvia.uco.es/bitstream/handle/10396/31882/T2_Gonzalez%20et%20al.2019_ForecastIrrigationEvent_completo.pdf?isAllowed=y&sequence=1) | Hourly hydrant flow from 2015 onward described, crop and farm information, southwest Spain. | No open raw file located; ask researchers/operator for data dictionary, time series, irrigation schedules and hydrant-network correspondence. |
| [ORMVASM Souss-Massa](https://www.ormvasm.ma/index.php/en/demarches-et-procedures/20-metiers/gestion-des-reseaux.html) | Moroccan operator; direct arid/semi-arid irrigation case. | Request operational records, valve maps, GIS and incident history. No operational files located. |
| [GRAIN canal map](https://doi.org/10.5281/zenodo.16786488), [ESSD paper](https://essd.copernicus.org/articles/18/1855/2026/essd-18-1855-2026.html) | Mapped canal vector dataset derived from mapping/ML, potential open-canal background. | Dataset page/download not verified; Moroccan or Mediterranean coverage must be checked before inclusion. Verify dataset license and OSM attribution obligations. Not hydraulic engineering topology. |
| [INCOVER](https://zenodo.org/records/3250180) | Spanish Almeria/Barcelona demonstration soil sensors and control thresholds. | Download/actual file inspection not achieved; schema, row totals and license unknown; not demonstrated pipe pressure data. |
| [Spain SiAR](https://datos.gob.es/en/blog/agroclimatic-information-system-irrigation-siar) | Weather stations in irrigated areas: temperature, humidity, wind, precipitation, radiation, ET0. | [Portal](https://www.siar.es/); select southern stations and appropriate timestamps, check terms; not retrieved. Supporting only. |
| [ESA Irrigation+](https://zenodo.org/records/8086046) | Satellite-estimated irrigation in Ebro/Po valley, regional context. | Original files, license and row counts unverified; modeled, no asset IDs. Po valley is in Europe, not assumed Moroccan climatic analogue. |
| [18 irrigation networks study](https://www.mdpi.com/2073-4441/13/7/899) | Spanish/Portuguese pressurized agricultural layouts, modeled pressure and energy potential. | Engineering input files not located; request EPANET models, pump curves and metered energy. |
| [FAO Morocco irrigation maps](https://www.fao.org/aquastat/en/geospatial-information/global-maps-irrigated-areas/irrigation-by-country/country/MAR/index.html) | Historical (circa 2004) irrigated area and basin context. | No files retrieved; no pipe topology or contemporary operation. |
| [Arenales land-use mapping](https://zenodo.org/records/20732113) | 2018-20 irrigable land raster, Castilla y Leon, European context. | No downloaded files; not water delivery. |
| [Spanish agricultural water-use data](https://zenodo.org/records/17144337) | 2001-22 provincial crop-based data; filter to southern areas. | Four CSVs reported; no files retrieved, row counts/terms unverified. |

Two additional research leads are cataloged but excluded from the delivered data because the actual geographic site and per-file row counts were not verified: [short drip pressure/flow trial](https://data.mendeley.com/datasets/w9594tjkwp/2) and [irrigation model-identification sensors/actuators](https://data.mendeley.com/datasets/cvy6m27bnr/1). No fabricated row counts, access credentials or claims of retrieved files are made for these leads.

## Same-network compatibility and coverage

| Requirement | Balerma | Arnesano | Doukkala |
|---|---|---|---|
| A: network graph, physical attributes | Engineering model, yes; schematic | Only sector/device identifiers | District raster; not topology |
| B: hydraulic pressure/flow/levels | Values can be simulated; no real series | Actual valve and environmental sensors; no hydraulic pressure/flow | No operational telemetry |
| C: delivery and demand | Static modeled junction demands | Estimated liters/real valve transitions | Model raster irrigation estimate |
| D: confirmed leaks/breaks | None | None (irrigation events are not leaks) | None |
| E: measured balance/losses | Simulated mass conservation only | No measured paired inflows/outflows | No paired measured meters |
| F: maintenance and condition | None | No repair/inspection logs | None |
| G: crop/weather/soil | None directly | Real soil sensors, reanalysis weather | Spatial modeled irrigation |
| H: optimization | Network pipe design/head limits can be explored | Control schedules and nominal rates | Regional demand planning; no energy/pressure |

The only locally verified direct linkage is the Arnesano source family: common 2025 farm and sector/device identifiers with overlapping periods, and derived views based on real and inferred streams. Link raw measurements to the corresponding device/sector and valve state using time and documented mapping (do not use timestamps across unrelated networks). Balerma and DiTEC are the same model family by source naming, but the latter is not downloaded. Doukkala raster and ORMVAD share geographic district context, not verified asset or time correspondence. No other links are established.

## Recommended project plan and missing data

**Best student hydraulic model: Balerma.** Keep it as a stable benchmark, preserve original INP, run EPANET/WNTR first, then explicitly generate a separate extended-period version with irrigation schedules. Produce labeled simulated baseline and leak/rupture events using model node/pipe IDs and scenario timestamps. Use simulated pressure and flow for anomaly localization; validate on held-out leak locations and periods; report simulation metrics only. No synthetic records were generated in this collection. Do not present simulated performance as field leak-detection accuracy.

**Best observed-data companion: Arnesano.** Build a real-time valve/sensor replay, sector-level data quality monitoring, irrigation schedule and estimated volume dashboard. Mark `is_raw`, provenance, units and time zone. Keep observed and inferred data separate. Evaluate irrigation-demand forecasting by time-based splits, avoiding future-feature leakage and correcting zone 5 nominal rate before volume analysis. Do not attach these values to Balerma nodes as if they were the same real system. They may be used as an explicitly transferred/synthetic scenario template only.

**Best Morocco-specific route:** request Doukkala/Souss-Massa operator data under university agreement, using the raster only for spatial demand context. If an operator provides a coherent real network, replace rather than mislabel the benchmark. DENORI is an alternative European field-data collaboration prospect.

Request a common anonymized `network_id` and stable `asset_id` across the following tables:

1. Network GIS/INP with pipes and endpoints, junctions, pump curves/efficiency, pressure-regulating valves, tanks, elevations, coordinates, meter-to-node IDs, units and timestamped changes.
2. SCADA data with timestamp (UTC/time-zone), sensor ID, asset ID, pressure/flow/level/energy, units, calibration, quality/status, and cadence. Prefer 1-15 minute telemetry across at least one complete irrigation season.
3. All inlet/outlet and farm/hydrant deliveries, meter readings, allocation schedules and storage levels, with associated timestamps and network IDs. Harmonize units and integration intervals. Balance = inlet volume - delivered volume - authorized non-delivery withdrawals - storage change; interpret residual with measurement uncertainty and potential errors, not automatically leaks.
4. Actual confirmed leak, pipe break and repair logs: affected asset ID, time first detected, confirmed location, repair/end time, severity and evidence. A missing report does not mean no leak occurred. Request maintenance history and planned works/service interruption records separately.
5. Pump operational status, energy meters, tariffs with effective date, curves and safe pressure limits, sensor calibration data, irrigation requirements. Do not invent an operator's settings.
6. Weather, crops/soil/ET as demand support, spatially and temporally aligned with the actual network.

## Retrieval accounting and verification scope

- **Three original network/data downloads**, total **72,639,533 bytes** (~72.64 MB decimal / 69.27 MiB): Balerma INP 137,640; Arnesano ZIP 44,483,799; Doukkala TIFF 28,018,094. Source archive includes supporting documentation/code; copies of documentation are also extracted. Original file count refers to these three downloaded data assets, not the derived/extracted copies or catalog.
- **11 delivered data CSVs**, **3,755,083 actual table rows**, excluding headers; total 199,655,443 bytes uncompressed. Counts are file rows, not independent observations. All qualify individually with >=2,000 rows and exact duplicate rows removed = 0. Across all 23 original archive member CSVs there were 10,268,253 data rows including repeated views and derived layers; do not add that count to the delivered count. No CEDEX, DiTEC or other lead rows counted as downloaded.
- `dataset_catalog.csv` is documentation, exempt from the 2,000-row requirement. The unchanged original ZIP retains four documented smaller source CSVs; they are not separately delivered. Original engineering and raster files are not held to CSV row minimum.
- Direct shell internet download attempts were refused by the environment; browser downloading worked for three original sources. The CEDEX browser export did not become a verified local file. The full DiTEC folder exceeds available disk/storage and download time, and only one Morocco source TIFF completed. Registration/permission or unverified links prevented other acquisitions. No paywalls or authentication restrictions were bypassed.
- Local checks: archive member streaming counts; delivered file counts/bytes; fields and blank-cell counts; timestamp bounds; flags; exact duplicate scan; EPANET section/reference checks; TIFF decode and publisher checksum. No independent sensor calibration, hydraulic solver convergence, model reruns or physical leak verification were performed. All results refer to observed files at time of collection. License information is per identified source; check unverified source terms before acquisition/redistribution.

## Delivered CSV inventory

Generated from the local audit. All sizes below are actual uncompressed bytes; archive member details and full schemas are in `dataset_catalog.csv` and `sources/local_audit.json`.

| Local path | Data rows | Bytes | Exact duplicates removed |
|---|---:|---:|---:|
| `irrigation_demand/arnesano/dataset_zone_1.csv` | 33,259 | 4,858,660 | 0 |
| `irrigation_demand/arnesano/dataset_zone_2.csv` | 33,259 | 4,839,550 | 0 |
| `irrigation_demand/arnesano/dataset_zone_3.csv` | 33,259 | 4,814,575 | 0 |
| `irrigation_demand/arnesano/dataset_zone_4.csv` | 33,259 | 4,868,178 | 0 |
| `irrigation_demand/arnesano/dataset_zone_5.csv` | 33,259 | 4,840,176 | 0 |
| `irrigation_demand/arnesano/preprocessed/dataset_zone_1_preprocessed.csv` | 9,531 | 1,760,164 | 0 |
| `irrigation_demand/arnesano/preprocessed/dataset_zone_2_preprocessed.csv` | 11,929 | 2,164,170 | 0 |
| `irrigation_demand/arnesano/preprocessed/dataset_zone_4_preprocessed.csv` | 12,676 | 2,333,917 | 0 |
| `irrigation_demand/arnesano/preprocessed/dataset_zone_5_preprocessed.csv` | 11,814 | 2,159,346 | 0 |
| `sensor_data/arnesano/MEASUREMENT_all.csv` | 486,894 | 26,603,330 | 0 |
| `sensor_data/arnesano/raw_actuators.csv` | 3,055,944 | 140,413,377 | 0 |
