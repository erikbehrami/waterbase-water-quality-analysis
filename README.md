# Waterbase Water Quality Analysis

Analysis of the EEA **[Waterbase – Water Quality ICM](https://sdi.eea.europa.eu/catalogue/srv/api/records/82e194cc-2506-411c-b341-9eb50b6ad5e0)** dataset (2026 release) for the course *Përgatitja dhe vizualizimi i të dhënave* (PVDH) 2026/27.

**Scope:** individual water-quality measurements of **12 core physico-chemical parameters** (nutrients, oxygen, field measurements, chloride) in **11 countries** — Kosovo, Albania, North Macedonia, Serbia, Bosnia and Herzegovina, Croatia, Greece, Bulgaria, plus Austria, Germany and Italy as EU references — for the years **2000–2024**. The scope and its justification are documented in [notebook 01](notebooks/01_collection_integration.ipynb).

## Getting started

```
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
jupyter lab
```

The raw data (4.4 GB) is **not** in the repo. Either run the download cell at the top of
[notebooks/01_collection_integration.ipynb](notebooks/01_collection_integration.ipynb) (it downloads and
unpacks exactly what is needed into `data/raw/`), or follow [data/README.md](data/README.md) manually.

## Pipeline

| # | Notebook | What it does |
|---|---|---|
| 01 | `01_collection_integration.ipynb` | Download & document the data, filter the 28.5 GB measurements table in chunks to the project scope, join the monitoring sites table, data quality report → **`subset.csv.gz`** |
| 02 | `02_cleaning_missing_values.ipynb` | Missing-value analysis & strategy, duplicates, units, categories, monthly/annual aggregation → **`clean.csv.gz`**, `clean_monthly.csv.gz`, `clean_annual.csv.gz` |
| 03 | `03_features_transformation.ipynb` | Stratified sampling, feature selection/creation, EU-limit flag, discretization, binarization, log transform, scaling, encoding and matrix-aware PCA → **`final.csv.gz`**, `sample_stratified.csv.gz`, `pca_scores.csv.gz` |
| 04 | `04_outlier_detection.ipynb` | IQR, Z-scores, Isolation Forest / LOF, method comparison |
| 05 | `05_remove_incorrect.ipynb` | Separate real extremes from errors, check against EU limits |
| 06 | `06_exploration.ipynb` | Summary statistics, distributions, correlations, PCA |
| 07 | `07_static_viz.ipynb` | Static charts (matplotlib/seaborn, PNG) |
| 08 | `08_multidimensional_viz.ipynb` | Parallel coordinates, PCA biplot, heatmaps, Plotly |
| — | Interactive dashboard | Power BI / Tableau: map, trends, filters — *link will appear here* |

## Phase 1 outputs

- `final.csv.gz`: 3,069,341 cleaned measurements with selected and engineered features.
- `sample_stratified.csv.gz`: reproducible 5% country × parameter × year sample (154,228 rows).
- `pca_scores.csv.gz`: matrix-aware PCA scores for 88,249 site × year × matrix records.

Notebook 03 preserves `Water (total)` and `Water (dissolved)` as separate matrices in PCA. Its PCA is preliminary: outlier detection and removal belong to Phase 2, after which PCA is rerun in notebook 06.

## Repository layout

```
data/raw/        the EEA delivery (gitignored — see data/README.md)
data/processed/  outputs of the pipeline (subset → clean → final)
notebooks/       the numbered pipeline above
```

## Data source

EEA, *Waterbase – Water Quality ICM*, 2026 release (`v2025_1` tables), published under the
[EEA standard re-use policy](https://www.eea.europa.eu/en/legal-notice). Measurements are reported by
the member countries through the WISE-6 data flow.

## License

The source code and notebooks in this repository are licensed under the
[MIT License](LICENSE). The Waterbase dataset is not covered by the MIT License
and remains subject to the original EEA terms and re-use policy.
