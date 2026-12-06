# Data

## `data/raw/` — the EEA delivery (gitignored, ~6 GB)

The raw data is not in the repo (too large). Two ways to get it:

1. **Automatic:** run the first cells of `notebooks/01_collection_integration.ipynb` — they download the
   delivery and unpack exactly the needed pieces.
2. **Manual:** download <https://sdi.eea.europa.eu/datashare/s/ZcJ37WK6oaWonFJ/download> (4.4 GB), save it
   as `data/raw/waterbase_v2025.zip`, and run the same notebook cells (they will skip the download and
   just extract).

Files the notebooks use, all inside `data/raw/`:

| File | Size | Note |
|---|---|---|
| `waterbase_v2025.zip` | 4.4 GB | the full EEA delivery (can be deleted after extraction) |
| `WISE6_DisaggregatedData-csv.zip` | 1.6 GB | measurements — **kept zipped**; the 28.5 GB CSV inside is streamed in chunks, never extracted. Uses Deflate64 compression → needs the `zipfile-deflate64` package |
| `Waterbase_v2025_1_S_WISE6_SpatialObject_DerivedData.csv` | 24 MB | monitoring sites / water bodies |
| `dataset_definition/` | 20 KB | official column definitions (4 CSVs) |
| `_filtered_scan.csv`, `_scan_stats.json` | 940 MB | cache of notebook 01's chunked scan — delete to force a full re-scan (~9 min) |

## `data/processed/` — pipeline outputs

| File | Produced by | Consumed by |
|---|---|---|
| `subset.csv` (1.24 GB — gitignored, committed as **`subset.csv.gz`**, 69 MB) | notebook 01 | notebook 02 |
| `clean.csv.gz`, `clean_monthly.csv.gz`, `clean_annual.csv.gz` | notebook 02 | notebooks 03+ |
| `final.csv.gz` (3,069,341 feature-engineered measurements) | notebook 03 | notebooks 04+ |
| `sample_stratified.csv.gz` (5% country × parameter × year sample) | notebook 03 | efficient modelling and visual checks |
| `pca_scores.csv.gz` (site × year × analysed-matrix PCA scores) | notebook 03 | exploration and visualisation |

Large CSV outputs are committed as `.csv.gz`; pandas reads them directly without manual decompression.
After cloning, recreate `subset.csv` either by running notebook 01 (needs the raw data) or directly from
the committed archive — from the repo root:

```
python -c "import gzip, shutil; shutil.copyfileobj(gzip.open('data/processed/subset.csv.gz','rb'), open('data/processed/subset.csv','wb'))"
```

## Review and exploration outputs

Generated locally by notebooks **04 → 05 → 06**. Phase I files are inputs and are not
overwritten. Review and exploration counts are displayed inside the notebooks.
Notebook 05 requires and validates the complete per-UID detector export from 04.
Notebook 06 reads the reviewed CSV directly; rerun 05 before 06 after input changes.

We organise outputs by purpose: `outliers/` for notebook 04, `review/` for
notebook 05 and `exploration/` for notebook 06, inside `data/processed/`.
Exploration tables are grouped into `statistics/`, `correlations/`, `aggregates/`
and `pca/`. Figures are embedded in notebooks 04 and 06, without duplicate PNG
files. Phase I paths are unchanged.

### `data/processed/outliers/`

| File(s) | Meaning |
|---|---|
| `outlier_flags.csv.gz` | One row per Phase I UID: nullable method flags, context and scores; read and validated by 05 |
| `outlier_group_stats.csv` | Comparable-group statistics, detection scales, epsilon and thresholds |

Additional outputs from 04:

| File(s) | Meaning |
|---|---|
| `multivariate_scores.csv.gz` | Selected monitoring occasions with detection-scale parameter values, model IDs and IF/LOF scores |
| `multivariate_coverage.csv`, `multivariate_preprocessing.csv` | Per-stratum eligibility/subsampling, model thresholds and fitted robust scaling |
| `lof_sensitivity.csv` | Neighbour and scaling sensitivity on the same selected occasions |
| `method_comparison.csv`, `method_overlap.csv` | Flag rates with explicit measurement/occasion denominators and shared-occasion overlap |
| `method_evidence.csv` | Cross-counts with EEA warnings, project exclusions and censoring; not ground-truth performance |
| `low_value_context.csv` | Low-pH/conductivity context without automatic unit correction |

Blank method flags mean unassessed; `False` means assessed and not flagged.
Multivariate flags are mapped only to the six contributing parameters. Sampling
is capped at 20,000 complete occasions per water-category/matrix stratum.

### `data/processed/review/`

| File(s) | Meaning |
|---|---|
| `phase2_clean.csv.gz` | Retained measurements, unique source UID, provenance and unresolved-review flags; input to 06 |
| `outlier_decisions.csv.gz` | One decision per input UID, reasons and available detector evidence |
| `removed_measurements.csv.gz` | Full audit context for excluded records; permits recovery |
| `detector_decisions.csv` | Per-method assessed, flagged, removed and retained-review counts |
| `decision_rules.csv`, `source_qc_inventory.csv`, `review_examples.csv` | Rule counts, EEA warning inventory and concrete case examples |
| `before_after_by_group.csv`, `before_after_by_country.csv` | Impact of exclusions in comparable groups |
| `sensitivity_without_review_flags.csv` | Diagnostic alternative excluding uncertain retained cases; not the delivered data |
| `groundwater_nitrate_reference_annual.csv` | Site/year/matrix nitrate reference screening; not a legal-compliance verdict |

### `data/processed/exploration/`

| File(s) | Meaning |
|---|---|
| `statistics/summary_by_*.csv`, `statistics/summary_country_year_parameter.csv` | Full-data descriptive statistics with units, water categories and matrices |
| `statistics/coverage_country_year.csv`, `statistics/river_seasonal_summary.csv` | Coverage and seasonal descriptive summaries |
| `aggregates/phase2_annual.csv.gz`, `aggregates/phase2_monthly.csv.gz` | Rebuilt observed aggregates; monthly output has no interpolation |
| `aggregates/country_trends_equal_station_weight.csv` | Station-weighted country trends with station/sample counts |
| `correlations/correlation_pairs.csv`, `correlations/covariance_pairs.csv`, `correlations/multivariate_coverage.csv` | Observed pairwise statistics and coverage, separately by category/matrix |
| `correlations/correlation_review_sensitivity.csv` | Correlation sensitivity on matched site-years |
| `pca/phase2_pca_scores.csv.gz` | Site/year scores with model IDs and row-level imputation fractions |
| `pca/phase2_pca_loadings.csv`, `pca/phase2_pca_variance.csv` | Component weights and explained variance per model |
| `pca/phase2_pca_models.csv`, `pca/phase2_pca_preprocessing.csv` | Model eligibility and fitted medians/scaling parameters |

`phase1_*` columns in the reviewed output preserve features fitted in Phase I;
06 computes its own modelling transformations. `value_clean` is unchanged for
retained records. `review_required=True` means uncertainty remains, not a confirmed
error. Do not treat an absent detector record as a negative prediction.

The 04 export is at `data/processed/outliers/outlier_flags.csv.gz`. Missing or
duplicate UIDs and mismatched context/values fail validation in 05. Rerun
**04 → 05 → 06** after input or method changes.
