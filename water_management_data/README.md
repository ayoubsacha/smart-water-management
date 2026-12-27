# Smart Water | Agricultural irrigation dataset package

Start with `catalog.md` for the findings, ranked recommendations, compatibility and missing data. `dataset_catalog.csv` is the machine-readable inventory with per-file metadata, source URLs, access status and licenses. Catalog rows are documentation, not project data. All paths are relative to this folder.

- `network_models/Balerma.inp`: original EPANET pressurized agricultural benchmark (Almeria, Spain). Model, not recorded measurements.
- `sensor_data/arnesano/`: observed agricultural IoT export and mixed real/inferred valve states (Arnesano, Italy).
- `irrigation_demand/arnesano/`: five combined sector series and four optional forecasting feature tables. Estimated liters, not metered discharge. Read the quality notes before use.
- `irrigation_demand/doukkala/`: original Moroccan 2017 modeled irrigation GeoTIFF; not measured hydraulic data.
- `sources/arnesano_mendeley_v2.zip`: original archive unchanged, including alternate layers and documented small-file exceptions. `sources/arnesano_documentation/` contains original documentation copies; `sources/local_audit.json` records local verification.
- `scripts/`: reproducible local audit, duplicate/geometry checks and catalog builder. Run using Python from any directory, review source scripts before rerunning; the audit/extraction scripts can regenerate outputs in this folder. No credentials required. Network retrieval was done via public browser links.

Eleven extracted dataset CSVs contain 3,755,083 rows total; all meet the minimum of 2,000 actual data rows. There are no confirmed historical leak or repair records. The three networks/locations are different and must not be joined as one physical network. Original licenses: Balerma CC BY-NC 4.0 per benchmark; Arnesano CC BY 4.0; Doukkala CC BY 4.0. See catalog for attribution and download limitations.
