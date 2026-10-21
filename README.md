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
| 01 | `01_collection_integration.ipynb` | Download & document the data, filter the 28.5 GB measurements table in chunks to the project scope, join the monitoring sites table, data quality report → **`subset.csv`** |
| 02 | `02_cleaning_missing_values.ipynb` | Missing-value analysis & strategy, duplicates, units, categories, monthly/annual aggregation → **`clean.csv`**, `clean_monthly.csv`, `clean_annual.csv` |
| 03 | `03_features_transformation.ipynb` | Feature engineering (season, exceeds-EU-limit flag, …), discretization, scaling, PCA → **`final.csv`** |
| 04 | `04_outlier_detection.ipynb` | IQR, Z-scores, Isolation Forest / LOF, method comparison |
| 05 | `05_remove_incorrect.ipynb` | Separate real extremes from errors, check against EU limits |
| 06 | `06_exploration.ipynb` | Summary statistics, distributions, correlations, PCA |
| 07 | `07_static_viz.ipynb` | Static charts (matplotlib/seaborn, PNG) |
| 08 | `08_multidimensional_viz.ipynb` | Parallel coordinates, PCA biplot, heatmaps, Plotly |
| — | Interactive dashboard | Power BI / Tableau: map, trends, filters — *link will appear here* |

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
