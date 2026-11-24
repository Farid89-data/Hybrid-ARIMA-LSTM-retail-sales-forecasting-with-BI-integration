"""POST-AUDIT QA checks for the audit remediation (writes to outputs/qa/ only).

Usage (from ``Code``)::

    python scripts/qa_audit_remediation.py

Checks
------
1. Planning export: no combined total label; one row per dataset and model; each per-model total equals
   that model's scored rows divided by its own seed count (recomputed from fact_forecast.csv).
2. Existing result files: SHA-256 of every file in the existing result folders, so later changes are
   detectable. The folders are read only; this script never writes to them.
3. Cache inventory: cache files without a manifest sidecar (legacy, reused unverified).
4. Sensitivity outputs: the POST-AUDIT EXPLORATORY header is present in every new output file.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from src import cache_manifest, config, export_powerbi  # noqa: E402

QA_DIR = config.OUTPUT_DIR / "qa"
EXISTING_FOLDERS = [
    config.CODE_DIR / "dashboard" / "data",
    config.OUTPUT_DIR / "tables",
    config.OUTPUT_DIR / "forecasts",
    config.OUTPUT_DIR / "metrics",
    config.OUTPUT_DIR / "model_comparisons",
    config.OUTPUT_DIR / "data_check",
]
NEW_OUTPUT_FOLDERS = [config.OUTPUT_DIR / "sensitivity"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_planning() -> dict:
    folder = config.CODE_DIR / "dashboard" / "data_planning_fix"
    planning = pd.read_csv(folder / "planning_totals.csv")
    fact = pd.read_csv(config.CODE_DIR / "dashboard" / "data_planning_fix" / "fact_forecast.csv")
    scored = fact[fact["scored"] == 1]
    export_powerbi.assert_no_combined_total(planning)  # raises if violated
    mismatches = []
    for (dataset, model), row in planning.set_index(["dataset", "model"]).iterrows():
        g = scored[(scored["dataset"] == dataset) & (scored["model"] == model)]
        n = g["seed"].nunique()
        if n != row["n_seeds"]:
            mismatches.append((dataset, model, "n_seeds"))
        if abs(g["forecast"].sum() / n - row["forecast_sales_scored"]) > 1e-6:
            mismatches.append((dataset, model, "forecast_sales_scored"))
        if abs((g["actual"] > g["upper"]).sum() / n - row["stockout_risk_days"]) > 1e-9:
            mismatches.append((dataset, model, "stockout_risk_days"))
    combined_labels = sorted(set(planning["model"].str.lower()) & export_powerbi.COMBINED_LABELS)
    return {
        "rows": int(len(planning)),
        "datasets": sorted(planning["dataset"].unique().tolist()),
        "models": sorted(planning["model"].unique().tolist()),
        "combined_labels_found": combined_labels,
        "mismatches": mismatches,
        "result": "PASS" if not mismatches and not combined_labels and len(planning) == 16 else "FAIL",
    }


def hash_existing() -> pd.DataFrame:
    rows = []
    for folder in EXISTING_FOLDERS:
        if not folder.exists():
            continue
        for path in sorted(p for p in folder.rglob("*") if p.is_file()):
            rows.append({"path": str(path.relative_to(config.CODE_DIR)).replace("\\", "/"),
                         "bytes": path.stat().st_size, "sha256": sha256(path),
                         "modified": pd.Timestamp(path.stat().st_mtime, unit="s").isoformat(timespec="seconds")})
    return pd.DataFrame(rows)


def legacy_inventory() -> pd.DataFrame:
    rows = []
    for folder in (config.INTERIM_DIR, config.FORECAST_DIR):
        for name in cache_manifest.legacy_files(folder):
            rows.append({"folder": str(folder.relative_to(config.CODE_DIR)).replace("\\", "/"), "file": name,
                         "status": "legacy: no manifest sidecar (reused unverified)"})
    return pd.DataFrame(rows)


def exploratory_headers() -> list[dict]:
    out = []
    for folder in NEW_OUTPUT_FOLDERS:
        for path in sorted(p for p in folder.rglob("*") if p.is_file()):
            first = path.read_text(encoding="utf-8").splitlines()[0]
            out.append({"path": str(path.relative_to(config.CODE_DIR)).replace("\\", "/"),
                        "has_header": "POST-AUDIT EXPLORATORY" in first})
    return out


def main() -> None:
    QA_DIR.mkdir(parents=True, exist_ok=True)
    report = {"planning_export": check_planning()}
    existing = hash_existing()
    existing.to_csv(QA_DIR / "existing_outputs_sha256.csv", index=False)
    legacy = legacy_inventory()
    legacy.to_csv(QA_DIR / "legacy_cache_inventory.csv", index=False)
    headers = exploratory_headers()
    report["exploratory_headers"] = {"files": len(headers), "all_marked": all(h["has_header"] for h in headers)}
    report["existing_outputs"] = {"files_hashed": int(len(existing))}
    report["legacy_cache_files"] = int(len(legacy))
    (QA_DIR / "qa_audit_remediation.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
