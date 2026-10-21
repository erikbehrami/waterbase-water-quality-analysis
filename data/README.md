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
| `clean.csv` (gitignored), `clean_monthly.csv`, `clean_annual.csv` | notebook 02 | notebooks 03+ |
| `final.csv` | notebook 03 | notebooks 04+ |

Files over GitHub's 100 MB limit are gitignored and, where feasible, committed as `.csv.gz` instead.
After cloning, recreate `subset.csv` either by running notebook 01 (needs the raw data) or directly from
the committed archive — from the repo root:

```
python -c "import gzip, shutil; shutil.copyfileobj(gzip.open('data/processed/subset.csv.gz','rb'), open('data/processed/subset.csv','wb'))"
```
