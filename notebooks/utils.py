"""Shared I/O and audit utilities for Phase II; scientific decisions live in the notebooks."""
from __future__ import annotations

import hashlib
from os.path import relpath
from pathlib import Path

import numpy as np
import pandas as pd


CATEGORIES = [
    "countryCode", "parameterWaterBodyCategory", "procedureAnalysedMatrix",
    "observedPropertyDeterminandCode", "observedPropertyDeterminandLabel",
    "resultUom", "metadata_observationStatus", "season", "value_level", "limit_rule",
]
GROUP = ["observedPropertyDeterminandCode", "parameterWaterBodyCategory",
         "procedureAnalysedMatrix", "resultUom"]
CONTEXT = ["countryCode", "monitoringSiteIdentifier", "parameterWaterBodyCategory",
           "procedureAnalysedMatrix", "observedPropertyDeterminandCode",
           "observedPropertyDeterminandLabel", "resultUom"]
LOG_CODES = {
    "CAS_14797-55-8", "CAS_14797-65-0", "CAS_14798-03-9", "CAS_14265-44-2",
    "CAS_7723-14-0", "EEA_31615-01-7", "EEA_3133-01-5", "CAS_16887-00-6",
    "EEA_3142-01-6",
}


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def save_table(frame, path, index=False, compresslevel=6):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    compression = {"method": "gzip", "compresslevel": compresslevel, "mtime": 0} if path.suffix == ".gz" else None
    frame.to_csv(path, index=index, compression=compression)
    print(f"{path.name}: {len(frame):,} rows; {path.stat().st_size / 2**20:.2f} MiB")


def load_phase1(root):
    """Attach UID only after verifying every shared key and value, in order."""
    processed = Path(root) / "data" / "processed"
    final = pd.read_csv(processed / "final.csv.gz", dtype={c: "category" for c in CATEGORIES},
                        parse_dates=["sampling_date"], low_memory=False)
    shared = ["countryCode", "monitoringSiteIdentifier", "parameterWaterBodyCategory",
              "procedureAnalysedMatrix", "observedPropertyDeterminandCode", "resultUom",
              "sampling_date", "value_clean", "parameterSampleDepth", "lat", "lon"]
    provenance = ["UID", "resultObservedValue", "procedureLOQValue", "metadata_statements",
                  "resultObservationStatus", "sampleIdentifier"]
    clean = pd.read_csv(processed / "clean.csv.gz", usecols=shared + provenance,
                        dtype={c: "category" for c in CATEGORIES if c in shared},
                        parse_dates=["sampling_date"], low_memory=False)
    if len(final) != len(clean):
        raise ValueError("Phase I files differ in row count; UID alignment must be rebuilt explicitly")
    for col in shared:
        a, b = final[col], clean[col]
        if col in ["parameterSampleDepth", "lat", "lon"]:
            match = np.isclose(a.to_numpy(float), b.to_numpy(float), rtol=1e-6, atol=1e-5, equal_nan=True)
        else:
            match = (a.eq(b) | (a.isna() & b.isna())).fillna(False).to_numpy()
        if not match.all():
            raise ValueError(f"Phase I alignment failed for {col}: {(~match).sum()} differences")
    assert clean.UID.notna().all() and clean.UID.is_unique
    for col in provenance:
        final[col] = clean[col].to_numpy()
    final["phase1_row_id"] = np.arange(len(final), dtype=np.int64)
    final["monitoringSiteIdentifier"] = final["monitoringSiteIdentifier"].astype("category")
    final["metadata_statements"] = final["metadata_statements"].astype("category")
    return final


def attach_detection_flags(frame, path):
    """Attach per-UID detector evidence without inferring unreported negatives.

    Null per-method flags remain null: a missing record or score does NOT establish
    that an observation was assessed by LOF/IF (possibly trained on a subset).
    """
    # Display paths from the project root, independently of the local checkout.
    display_path = Path(relpath(path, Path(__file__).resolve().parent.parent)).as_posix()
    out = frame.copy()
    out["detector_record_present"] = False
    out["detector_positive"] = False
    out["detector_record_review"] = False
    if not Path(path).exists():
        return out, {"status": "pending_04_export", "path": display_path, "rows": 0, "flag_columns": []}
    flags = pd.read_csv(path, low_memory=False, float_precision="round_trip")
    if "sampling_date" in flags:
        flags["sampling_date"] = pd.to_datetime(flags["sampling_date"])
    if "UID" not in flags or flags.UID.isna().any() or not flags.UID.is_unique:
        raise ValueError("04 export must have one non-null unique UID per measurement; export sample scores separately")
    if not flags.UID.isin(frame.UID).all():
        raise ValueError("04 export contains UIDs not present in current Phase I inputs")
    check = [c for c in ["value_clean", "countryCode", "monitoringSiteIdentifier",
                         "observedPropertyDeterminandCode", "procedureAnalysedMatrix",
                         "parameterWaterBodyCategory", "sampling_date", "resultUom"] if c in flags]
    aligned = frame.set_index("UID").loc[flags.UID]
    for col in check:
        if not (aligned[col].reset_index(drop=True).eq(flags[col]) |
                (aligned[col].reset_index(drop=True).isna() & flags[col].isna())).all():
            raise ValueError(f"04 export is stale or mismatched: {col}")
    flag_cols = [c for c in flags if c.endswith("_flag") or c == "iqr_mild"]
    if not flag_cols:
        raise ValueError("04 export must contain *_flag columns or iqr_mild")
    truth = {"true": True, "false": False, "1": True, "0": False, "1.0": True, "0.0": False}
    for col in flag_cols:
        values = flags[col].astype("string").str.lower().str.strip()
        if (values.notna() & ~values.isin(truth)).any():
            raise ValueError(f"Unknown boolean label in {col}")
        flags[col] = values.map(truth).astype("boolean")
        out["detector_" + col] = out.UID.map(flags.set_index("UID")[col]).astype("boolean")
    main_cols = [c for c in flag_cols if c != "iqr_mild"]
    if not main_cols:
        raise ValueError("04 must export main method flags; mild IQR alone is not the main decision")
    for col in ["group_id", "z_score", "robust_z", "if_score", "lof_score", "occasion_id", "model_id"]:
        if col in flags:
            out["detector_" + col] = out.UID.map(flags.set_index("UID")[col])
    positive = flags[main_cols].fillna(False).any(axis=1)
    unknown = flags[main_cols].isna().all(axis=1)
    out["detector_record_present"] = out.UID.isin(flags.UID)
    out["detector_positive"] = out.UID.isin(flags.loc[positive, "UID"])
    out["detector_record_review"] = out.UID.isin(flags.loc[unknown, "UID"])
    return out, {"status": "loaded_04_export", "path": display_path, "rows": len(flags),
                 "flag_columns": flag_cols, "sha256": sha256(path),
                 "missing_method_values": "not assessed or not reported; never treated as negative"}


def physical_screen(frame):
    """Project exclusion/review rules, not EU standards or universal chemical limits."""
    value = frame.value_clean
    label = frame.observedPropertyDeterminandLabel
    aqueous = frame.procedureAnalysedMatrix.isin(["Water (total)", "Water (dissolved)"])
    concentration = frame.resultUom.astype("string").str.startswith("mg/L", na=False)
    rules = pd.DataFrame(index=frame.index)
    rules["nonfinite_value"] = ~np.isfinite(value)
    rules["negative_concentration_or_conductivity"] = value.lt(0) & (concentration | label.eq("Electrical conductivity"))
    rules["ph_outside_project_range"] = aqueous & label.eq("pH") & ~value.between(0, 14)
    rules["temperature_outside_monitoring_envelope"] = aqueous & label.eq("Water temperature") & ~value.between(-10, 100)
    rules["aqueous_concentration_above_1e6_mgL"] = aqueous & concentration & value.gt(1_000_000)
    # These remain REVIEW ONLY. A monitoring-context assumption is not enough to
    # reconstruct a valid result or prove an error in supersaturated/brine water.
    rules["review_oxygen_above_100_mgL"] = aqueous & label.eq("Dissolved oxygen") & value.gt(100)
    rules["review_conductivity_above_1e6_uScm"] = aqueous & label.eq("Electrical conductivity") & value.gt(1_000_000)
    return rules.fillna(False)


def combined_reasons(rules):
    reasons = pd.Series("", index=rules.index, dtype="string")
    for name in rules:
        selected = rules[name].fillna(False)
        reasons.loc[selected] = reasons.loc[selected] + name + ";"
    return reasons.str.rstrip(";")


def summary(frame, keys, value="value_clean"):
    out = frame.groupby(keys, observed=True, dropna=False).agg(
        n=(value, "size"), stations=("monitoringSiteIdentifier", "nunique"),
        mean=(value, "mean"), median=(value, "median"), std=(value, "std"),
        minimum=(value, "min"), q25=(value, lambda s: s.quantile(.25)),
        q75=(value, lambda s: s.quantile(.75)), maximum=(value, "max"),
        skewness=(value, "skew"), excess_kurtosis=(value, lambda s: s.kurt()),
    ).reset_index()
    return out


def aggregate(frame, period):
    keys = CONTEXT + [period]
    result = frame.groupby(keys, observed=True, dropna=False).agg(
        mean_value=("value_clean", "mean"), median_value=("value_clean", "median"),
        min_value=("value_clean", "min"), max_value=("value_clean", "max"),
        n_samples=("UID", "size"), pct_below_loq=("is_below_loq", "mean"),
        review_fraction=("review_required", "mean"),
    ).reset_index()
    result["pct_below_loq"] *= 100
    return result


def correlated_pairs(wide, min_pairs=30):
    """Pairwise observed correlations: NO median imputation before correlation."""
    present = wide.notna().astype("int64")
    counts = present.T @ present
    pearson = wide.corr(method="pearson", min_periods=min_pairs)
    spearman = wide.corr(method="spearman", min_periods=min_pairs)
    covariance = wide.cov(min_periods=min_pairs)
    rows = []
    for i, first in enumerate(wide.columns):
        for second in wide.columns[i+1:]:
            rows.append({"parameter_1": first, "parameter_2": second,
                         "n_pairs": int(counts.loc[first, second]),
                         "pearson": pearson.loc[first, second],
                         "spearman": spearman.loc[first, second],
                         "covariance": covariance.loc[first, second]})
    pairs = pd.DataFrame(rows)
    pairs["absolute_difference"] = (pairs.pearson-pairs.spearman).abs()
    return pairs, counts, pearson, spearman, covariance

