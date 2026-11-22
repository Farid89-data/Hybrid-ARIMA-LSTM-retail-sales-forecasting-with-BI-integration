"""POST-AUDIT EXPLORATORY sensitivity analyses on the existing saved forecasts (audit A10, A11, A09).

Nothing here retrains a model, changes the test set or overwrites an existing table. All inputs are
``outputs/forecasts/<dataset>_all_test_with_intervals.csv.gz`` and ``outputs/metrics/evaluation_summary.json``.
Outputs go to new folders under ``outputs/sensitivity/``. Every output carries the header line
``POST-AUDIT EXPLORATORY``. The test set was inspected before these analyses, so they are exploratory
and must not be presented as confirmatory (see the audit's Priority 2 and E01 notes).

What is computed
----------------
1. **Origin-level paired MASE** (3a). For each origin, the store-average MASE of each model is computed
   for each seed (mean over stores of the per-store mean of |error| / scale over scored days in the origin).
   The five seeds are then averaged *within the origin*, and only then compared. The paired difference is
   hybrid minus comparator, so a negative value favours the hybrid. Reported: mean difference, a
   percentile bootstrap interval that resamples **origins** (not days, stores or seeds), and sign counts.
2. **Horizon-stratified Diebold-Mariano** (3b). The scaled loss per target day (cross-store mean, as in
   ``scripts/run_evaluation.py``) is restricted to horizon buckets h1-7, h8-14 and h15-28. The HLN correction
   uses h equal to the bucket's largest horizon. Seeds are paired as in the existing DM table. Holm adjustment
   across the three buckets, for each comparator, seed and loss.
3. **Interval coverage by horizon** (3c), with the calibration note.

Caveats carried into the outputs: only 14 (M5) and 7 (Rossmann) origins exist, so the origin bootstrap is
coarse; day-level DM within a horizon bucket uses a subsequence of days, which breaks the autocorrelation
structure the HLN variance assumes; the interval calibration used validation forecasts from a different predictor
and seed (see :func:`coverage_table`).

Usage (from ``Code``)::

    python -m src.sensitivity_origin
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from . import config
from . import statistical_tests as st

HEADER = "POST-AUDIT EXPLORATORY"
SENS_DIR = config.OUTPUT_DIR / "sensitivity"
ORIGIN_DIR = SENS_DIR / "origin_paired"
DM_DIR = SENS_DIR / "horizon_dm"
COVERAGE_DIR = SENS_DIR / "coverage"
COMPARATORS = ("arima", "ffnn", "lstm")
BUCKETS = {"h1-7": (1, 7), "h8-14": (8, 14), "h15-28": (15, 28)}
BOOTSTRAP_REPS = 10_000
BOOTSTRAP_SEED = 20260
NOMINAL = config.PI_LEVEL


# --------------------------------------------------------------------------- helpers


def header_lines(description: str) -> str:
    return f"# {HEADER}: {description}\n# Not confirmatory. The saved test set was examined before these analyses.\n"


def horizon_bucket(horizon) -> np.ndarray:
    """Label each horizon with its bucket (h1-7, h8-14, h15-28); None outside 1 to 28."""
    h = np.atleast_1d(np.asarray(horizon, dtype=float))
    out = np.full(h.shape, None, dtype=object)
    for label, (lo, hi) in BUCKETS.items():
        out[(h >= lo) & (h <= hi)] = label
    return out


def load_test(name: str) -> pd.DataFrame:
    """Saved test forecasts for all models and seeds (the existing file; read only)."""
    return pd.read_csv(config.FORECAST_DIR / f"{name}_all_test_with_intervals.csv.gz")


def primary_hybrid(name: str) -> str:
    """Validation-selected primary hybrid recorded by ``scripts/run_evaluation.py``."""
    summary = json.loads((config.METRIC_DIR / "evaluation_summary.json").read_text(encoding="utf-8"))
    return summary[name]["primary_hybrid"]


def origin_store_mase(test: pd.DataFrame, model: str, seed: int) -> pd.Series:
    """Store-average MASE per origin for one model and seed (index: origin_index)."""
    g = test[(test["model"] == model) & (test["seed"] == seed) & test["eval"].astype(bool)]
    scaled = (g["actual"] - g["forecast"]).abs() / g["scale"]
    per_store = scaled.groupby([g["origin_index"], g["series_id"]]).mean()
    return per_store.groupby(level=0).mean()


def origin_mase(test: pd.DataFrame, model: str) -> pd.Series:
    """Origin-level MASE for one model: the five seeds are averaged *within each origin*.

    Statistical models have one run (seed 0). Network models use their five seeds, which
    must share the same origins; the comparison then uses one value per origin.
    """
    seeds = sorted(test.loc[test["model"] == model, "seed"].unique())
    per_seed = pd.concat({s: origin_store_mase(test, model, s) for s in seeds}, axis=1)
    return per_seed.mean(axis=1)


def paired_origin_table(test: pd.DataFrame, primary: str, comparators=COMPARATORS) -> pd.DataFrame:
    """One row per origin and comparator with both seed-averaged origin MASEs and their difference."""
    dates = test.drop_duplicates("origin_index").set_index("origin_index")["origin_date"]
    prim = origin_mase(test, primary)
    rows = []
    for comp in comparators:
        other = origin_mase(test, comp)
        common = prim.index.intersection(other.index)
        for o in common:
            rows.append({
                "comparator": comp,
                "origin_index": int(o),
                "origin_date": dates.loc[o],
                "mase_primary": float(prim.loc[o]),
                "mase_comparator": float(other.loc[o]),
                "diff_primary_minus_comparator": float(prim.loc[o] - other.loc[o]),
            })
    return pd.DataFrame(rows)


def bootstrap_mean_ci(values, reps: int = BOOTSTRAP_REPS, seed: int = BOOTSTRAP_SEED,
                      level: float = 0.95) -> tuple[float, float]:
    """Percentile bootstrap interval for the mean, resampling the entries (here: origins) with replacement."""
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(reps, len(x)))
    means = x[idx].mean(axis=1)
    alpha = (1 - level) / 2
    return float(np.quantile(means, alpha)), float(np.quantile(means, 1 - alpha))


def sign_counts(diffs) -> dict:
    """Origins on which the primary has the smaller MASE (wins), larger (losses) or equal (ties)."""
    d = np.asarray(diffs, dtype=float)
    d = d[np.isfinite(d)]
    wins, losses, ties = int((d < 0).sum()), int((d > 0).sum()), int((d == 0).sum())
    n = wins + losses
    # Exact two-sided binomial sign test on non-tied origins (descriptive only).
    p = float(stats.binomtest(min(wins, losses), n, 0.5).pvalue) if n else float("nan")
    return {"primary_better_origins": wins, "primary_worse_origins": losses, "tied_origins": ties,
            "sign_test_p_two_sided": p}


def summarise_paired(table: pd.DataFrame) -> pd.DataFrame:
    """Summary per comparator: mean difference, origin bootstrap CI, median and sign counts."""
    rows = []
    for comp, g in table.groupby("comparator"):
        d = g["diff_primary_minus_comparator"].to_numpy()
        lo, hi = bootstrap_mean_ci(d)
        rows.append({
            "comparator": comp,
            "n_origins": int(len(d)),
            "mean_diff_mase": float(np.mean(d)),
            "bootstrap_ci_low_95": lo,
            "bootstrap_ci_high_95": hi,
            "median_diff_mase": float(np.median(d)),
            "bootstrap_reps": BOOTSTRAP_REPS,
            **sign_counts(d),
        })
    return pd.DataFrame(rows)


def bucket_loss(test: pd.DataFrame, model: str, seed: int, bucket: str, kind: str) -> pd.Series:
    """Scaled loss per target day, cross-store mean, using only horizons in ``bucket``."""
    lo, hi = BUCKETS[bucket]
    g = test[(test["model"] == model) & (test["seed"] == seed) & test["eval"].astype(bool)]
    g = g[(g["horizon"] >= lo) & (g["horizon"] <= hi)]
    err = (g["actual"] - g["forecast"]) / g["scale"]
    loss = err.abs() if kind == "absolute" else err ** 2
    return loss.groupby(g["day_index"]).mean()


def horizon_dm(test: pd.DataFrame, primary: str, comparator: str, kind: str = "squared") -> pd.DataFrame:
    """Horizon-stratified DM-HLN tests of primary versus comparator, paired by seed.

    Network seeds are paired seed by seed. A single comparator run (seed 0) is paired with every primary seed.
    Holm adjustment is applied over the three buckets for each seed.
    """
    p_seeds = sorted(test.loc[test["model"] == primary, "seed"].unique())
    c_seeds = sorted(test.loc[test["model"] == comparator, "seed"].unique())
    rows = []
    for s in p_seeds:
        cs = s if s in c_seeds else c_seeds[0]
        raw = {}
        for bucket in BUCKETS:
            lp = bucket_loss(test, primary, s, bucket, kind)
            lc = bucket_loss(test, comparator, cs, bucket, kind)
            common = lp.index.intersection(lc.index)
            diff = (lp.loc[common] - lc.loc[common]).to_numpy()
            h_max = BUCKETS[bucket][1]
            raw[bucket] = st.diebold_mariano(diff, h_max)
        adj = st.holm_adjust([raw[b].p_value for b in BUCKETS])
        for (bucket, res), p_adj in zip(raw.items(), adj):
            rows.append({
                "comparator": comparator,
                "loss": kind,
                "primary_seed": int(s),
                "comparator_seed": int(cs),
                "horizon_bucket": bucket,
                "hln_h": BUCKETS[bucket][1],
                "n_days": res.n,
                "mean_loss_diff_primary_minus_comparator": res.mean_differential,
                "dm_stat": res.statistic,
                "p_value": res.p_value,
                "p_holm_over_buckets": p_adj,
                "variance_method": res.variance_method,
            })
    return pd.DataFrame(rows)


def coverage_table(test: pd.DataFrame) -> pd.DataFrame:
    """Empirical coverage of the saved 95% intervals by model, seed mean and horizon bucket.

    CALIBRATION NOTE (A09): the saved intervals are split-conformal intervals whose quantiles come from the
    validation forecasts of each model. For the network models those validation forecasts are the tuning run
    (seed 1 only). The intervals are then applied to five refitted seeds. The calibration predictor and seed
    therefore differ from the evaluated ones, and no finite-sample coverage guarantee is claimed.
    """
    g = test[test["eval"].astype(bool) & test["lower"].notna() & test["upper"].notna()].copy()
    g["bucket"] = horizon_bucket(g["horizon"])
    g["covered"] = ((g["actual"] >= g["lower"]) & (g["actual"] <= g["upper"])).astype(float)
    per_seed = g.groupby(["model", "seed", "bucket"])["covered"].mean().reset_index()
    per_seed_all = g.groupby(["model", "seed"])["covered"].mean().reset_index()
    overall = per_seed_all.groupby("model")["covered"].mean().rename("coverage_all_horizons")
    by_bucket = per_seed.groupby(["model", "bucket"])["covered"].mean().unstack("bucket")
    out = pd.concat([overall, by_bucket], axis=1).reset_index()
    out.insert(1, "nominal", NOMINAL)
    out["n_seeds"] = out["model"].map(test.groupby("model")["seed"].nunique())
    return out


# --------------------------------------------------------------------------- runner


def _write_csv(frame: pd.DataFrame, path: Path, description: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(header_lines(description))
        frame.to_csv(handle, index=False)


def run(datasets=("m5", "rossmann")) -> dict:
    """Compute and write all sensitivity outputs. Returns a dictionary of the headline numbers."""
    summaries, headline = {}, {}
    for name in datasets:
        test = load_test(name)
        primary = primary_hybrid(name)
        table = paired_origin_table(test, primary)
        summary = summarise_paired(table)
        summaries[name] = (primary, summary)
        _write_csv(table, ORIGIN_DIR / f"{name}_origin_paired_mase.csv",
                   f"origin-level paired MASE, {name}, primary {primary} minus comparator")
        _write_csv(summary, ORIGIN_DIR / f"{name}_origin_paired_summary.csv",
                   f"origin bootstrap summary, {name}")
        dm_frames = []
        for comp in COMPARATORS:
            for kind in ("squared", "absolute"):
                dm_frames.append(horizon_dm(test, primary, comp, kind))
        dm = pd.concat(dm_frames, ignore_index=True)
        dm.insert(0, "primary", primary)
        dm.insert(0, "dataset", name)
        _write_csv(dm, DM_DIR / f"{name}_horizon_dm.csv",
                   f"horizon-stratified DM-HLN, {name}, primary {primary}; existing dm tables untouched")
        cov = coverage_table(test)
        cov.insert(0, "dataset", name)
        _write_csv(cov, COVERAGE_DIR / f"{name}_interval_coverage.csv",
                   f"interval coverage by horizon bucket, {name}; calibration from validation forecasts of a "
                   "different predictor and seed (A09)")
        headline[name] = {"primary": primary, "summary": summary.to_dict(orient="records")}
    _write_summary_markdown(summaries, headline)
    return headline


def _write_summary_markdown(summaries: dict, headline: dict) -> None:
    lines = [
        f"# {HEADER}: sensitivity summary (audit A10, A11, A09)",
        "",
        "Not confirmatory. The saved test set was examined before these analyses. No model was retrained and no existing table was overwritten.",
        "",
        "## Origin-level paired MASE (primary hybrid minus comparator; negative favours the hybrid)",
        "",
    ]
    for name, (primary, summary) in summaries.items():
        lines += [f"### {name} (primary hybrid: {primary})", "",
                  "| Comparator | Origins | Mean diff | Bootstrap 95% CI (origins) | Median diff | Primary better / worse / tied | Sign test p |",
                  "|---|---|---|---|---|---|---|"]
        for r in summary.itertuples():
            lines.append(f"| {r.comparator} | {r.n_origins} | {r.mean_diff_mase:.4f} | "
                         f"[{r.bootstrap_ci_low_95:.4f}, {r.bootstrap_ci_high_95:.4f}] | {r.median_diff_mase:.4f} | "
                         f"{r.primary_better_origins} / {r.primary_worse_origins} / {r.tied_origins} | "
                         f"{r.sign_test_p_two_sided:.4f} |")
        lines.append("")
    lines += [
        "## Files",
        "",
        "- `origin_paired/` origin-level tables and summaries",
        "- `horizon_dm/` horizon-stratified DM tests (new; existing `outputs/tables/*_dm_tests.csv` untouched)",
        "- `coverage/` interval coverage by horizon bucket, with the calibration note",
        "",
        "Caveats: 14 (M5) and 7 (Rossmann) origins only; origin bootstrap is coarse. Day-level DM within a horizon "
        "bucket uses a subsequence of days. Interval calibration used validation forecasts from a different "
        "predictor and seed (A09).",
        "",
    ]
    path = SENS_DIR / "SUMMARY_POST_AUDIT.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    print(json.dumps(run(), indent=2, default=str))
