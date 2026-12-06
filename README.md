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
| 04 | `04_outlier_detection.ipynb` | IQR, classic/robust Z-scores, Isolation Forest and LOF; sensitivity, method comparisons and all-UID detector export |
| 05 | `05_remove_incorrect.ipynb` | Source-QC/domain review, reversible decisions, EU nitrate reference screening; validates and reviews 04 flags and scores |
| 06 | `06_exploration.ipynb` | Summary statistics, distributions, country/season/year comparisons, Pearson/Spearman, covariance, pair plots and separate PCA models |
| 07 | `07_static_viz.ipynb` | Planned: static charts (matplotlib/seaborn, PNG) |
| 08 | `08_multidimensional_viz.ipynb` | Planned: parallel coordinates, PCA biplot, heatmaps, Plotly |
| — | Interactive dashboard | Power BI / Tableau: map, trends, filters — *link will appear here* |

## Phase 1 outputs

- `final.csv.gz`: 3,069,341 cleaned measurements with selected and engineered features.
- `sample_stratified.csv.gz`: reproducible 5% country × parameter × year sample (154,228 rows).
- `pca_scores.csv.gz`: matrix-aware PCA scores for 88,249 site × year × matrix records.

Notebook 03 preserves `Water (total)` and `Water (dissolved)` as separate matrices in PCA. Its PCA is preliminary: outlier detection and removal belong to Phase 2, after which PCA is rerun in notebook 06.

## Phase 2 — review and exploration

Phase I remains unchanged. Run notebooks **04 → 05 → 06** on its committed
outputs; no new raw-data download is required.

Use the same Jupyter workflow as notebooks 01–03. After installing the
requirements in the project's virtual environment, start Jupyter Lab:

```bash
jupyter lab
```

Open `04_outlier_detection.ipynb`, select the project's Python environment,
and choose **Restart Kernel and Run All Cells**. Save the notebook with its outputs.
Repeat for `05_remove_incorrect.ipynb`, then `06_exploration.ipynb`. Each notebook
loads its inputs, saves its tables and displays figures directly inside the notebook.

`notebooks/utils.py` contains shared helper functions imported by the
notebooks; it does not run the analysis separately.

### Integration and method coverage

04 exports every Phase I UID to `data/processed/outliers/outlier_flags.csv.gz`.
05 verifies UID coverage, context and measurement values before linking the flags
and scores. Its reviewed dataset includes detector-linkage indicators checked by 06.
Rerun all three notebooks in order after changing inputs or detector settings.

Univariate detection assesses 3,069,294 measurements; 47 have insufficient group
coverage. IF/LOF assess the same 56,366 of 78,051 complete monitoring occasions,
separately within eight water-category/matrix strata. Each stratum uses at most
20,000 reproducibly sampled occasions; unselected cases remain unassessed.
LOF neighbour settings (10/20/50) and StandardScaler versus RobustScaler are
compared. There are no verified anomaly labels, so no accuracy claim is made.

Flags are nullable: `False` means assessed and not flagged, missing means not
assessed. Mild IQR is an alternative threshold, not an additional main vote.
Multivariate flags concern combinations of parameters and are review clues,
not instructions to delete every contributing measurement.

### Review policy and interpretation

- 04 and 05 verify Phase I row alignment before attaching the unique source `UID`.
- 05 exports per-method keep/remove counts and preserves detector scores in the audit trail.
- Explicit project acceptance rules exclude nonfinite/negative concentration
  results and grossly implausible pH, temperature and aqueous concentrations.
  These are documented analytical assumptions, not universal legal/physical bounds.
- Other source warnings, detector positives and uncertain extremes are retained
  with review flags. No unit is guessed and no value is capped.
- The nitrate reference is limited to groundwater, aqueous matrices and
  `mg/L as NO3`. Censored values are distinguished. This retrospective comparison
  is **not a compliance assessment**, particularly for non-EU countries and
  pre-Directive years.
- 06 keeps water categories and matrices separate, saves pairwise correlation
  counts, refits PCA within each eligible category/matrix, and reports sensitivity
  to retained review cases. PCA scores from different models are not comparable.

Detector outputs belong under `data/processed/outliers/`; review outputs remain
under `data/processed/review/`. Notebook 06 organises `data/processed/exploration/`
into `statistics/`, `correlations/`, `aggregates/` and `pca/`. Charts are embedded
in the notebooks; duplicate PNG exports are not created for Phase II.
See [the data inventory](data/README.md).
The all-row decision register and separate removed-record file make every
exclusion recoverable. Charts in 06 are analysis outputs; the planned Phase III
notebooks/dashboard remain separate work.

### Method and reference sources

The professor's three supplied exercises inform EDA, scaling and comparison methods.
Relevant public references:

- [Groundwater Directive 2006/118/EC, historical consolidated text](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02006L0118-20140711)
- [Directive 2009/90/EC: below-LOQ treatment for means](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32009L0090)
- [USGS pH field measurement](https://pubs.usgs.gov/twri/twri9a6/twri9a64/twri9a_Section6.4_ver1.2.pdf)
- [pandas pairwise correlation](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.corr.html)
- [scikit-learn LOF](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.LocalOutlierFactor.html)
- [scikit-learn Isolation Forest](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html)
- [scikit-learn PCA](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html)

## Repository layout

```
data/raw/        the EEA delivery (gitignored — see data/README.md)
data/processed/  Phase I outputs (subset → clean → final)
  outliers/     detector outputs from 04
  review/       reviewed data and decisions from 05
  exploration/  statistics/, correlations/, aggregates/, pca/ from 06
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
