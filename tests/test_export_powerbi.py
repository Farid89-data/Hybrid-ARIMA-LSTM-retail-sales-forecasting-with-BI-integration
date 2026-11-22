"""Acceptance values written for the dashboard test plan (D07).

POST-AUDIT (A06/A08/A31): planning totals are one row per model; no combined total across models
or seed labels may appear in an export.
"""

from pathlib import Path

import pandas as pd
import pytest

from src.export_powerbi import (
    PLANNING_COLUMNS,
    acceptance_values,
    assert_no_combined_total,
    build_dim_date,
    planning_totals,
)


def planning_frame():
    # Two models: "arima" (1 seed, seed label 0) and "ffnn" (2 seeds, labels 1 and 2).
    rows = [
        # model, seed, series, actual, forecast, lower, upper
        ("arima", 0, "M5|A", 100.0, 90.0, 80.0, 110.0),
        ("arima", 0, "M5|A", 50.0, 60.0, 40.0, 55.0),
        ("ffnn", 1, "M5|A", 100.0, 95.0, 85.0, 105.0),
        ("ffnn", 1, "M5|A", 50.0, 52.0, 45.0, 51.0),
        ("ffnn", 2, "M5|A", 100.0, 97.0, 90.0, 99.0),
        ("ffnn", 2, "M5|A", 50.0, 49.0, 40.0, 53.0),
    ]
    return pd.DataFrame(rows, columns=["model", "seed", "series_key", "actual", "forecast", "lower", "upper"])


def test_planning_totals_one_row_per_model():
    t = planning_totals(planning_frame(), "M5")
    assert list(t.columns) == PLANNING_COLUMNS
    assert sorted(t["model"]) == ["arima", "ffnn"]
    assert t["model"].is_unique
    assert set(t["dataset"]) == {"M5"}


def test_each_per_model_total_equals_that_models_rows_over_its_seeds():
    f = planning_frame()
    t = planning_totals(f, "M5").set_index("model")
    for model, g in f.groupby("model"):
        n = g["seed"].nunique()
        assert t.loc[model, "n_seeds"] == n
        assert t.loc[model, "forecast_sales_scored"] == pytest.approx(g["forecast"].sum() / n)
        assert t.loc[model, "actual_sales_scored"] == pytest.approx(g["actual"].sum() / n)
        assert t.loc[model, "stockout_risk_days"] == pytest.approx((g["actual"] > g["upper"]).sum() / n)
        assert t.loc[model, "overstock_risk_days"] == pytest.approx((g["actual"] < g["lower"]).sum() / n)


def test_combined_total_across_models_is_absent_from_output():
    t = planning_totals(planning_frame(), "M5")
    assert_no_combined_total(t)  # per-model table passes
    combined = pd.concat([t, pd.DataFrame([{"dataset": "M5", "model": "All models"}])], ignore_index=True)
    with pytest.raises(ValueError, match="combined"):
        assert_no_combined_total(combined)


def test_combined_total_across_seed_labels_is_rejected():
    # Same model listed twice in one dataset (for example, one row per seed label) must fail.
    t = planning_totals(planning_frame(), "M5")
    doubled = pd.concat([t, t.iloc[[1]]], ignore_index=True)
    with pytest.raises(ValueError, match="more than one row"):
        assert_no_combined_total(doubled)


def test_old_all_model_total_is_not_any_model_value():
    # The defect (A06): sum over all models divided by the number of seed labels (6 here: 0,1,2).
    f = planning_frame()
    old_total = f["forecast"].sum() / f["seed"].nunique()
    t = planning_totals(f, "M5")
    assert old_total not in set(t["forecast_sales_scored"].round(9))


def test_export_csv_written_by_planning_table_has_no_combined_label(tmp_path):
    t = planning_totals(planning_frame(), "M5")
    path = tmp_path / "planning_totals.csv"
    t.to_csv(path, index=False)
    written = pd.read_csv(path)
    assert_no_combined_total(written)
    assert not written["model"].str.lower().isin(["all", "all models", "combined", "total"]).any()


def test_post_fix_export_file_has_no_combined_total_when_present():
    # Checks the real export written by scripts/export_dashboard.py --out (skipped if not yet run).
    from src import config
    path = config.CODE_DIR / "dashboard" / "data_planning_fix" / "planning_totals.csv"
    if not path.exists():
        pytest.skip("post-fix export not generated yet")
    written = pd.read_csv(path)
    assert_no_combined_total(written)
    assert set(written["model"]) == {"snaive", "arima", "ets", "ffnn", "lstm", "hyb_d", "hyb_ms", "hyb_z"}
    assert set(written["dataset"]) == {"M5", "Rossmann"}


def test_per_model_safety_stock_matches_bounds():
    t = planning_totals(planning_frame(), "M5").set_index("model")
    f = planning_frame()
    g = f[f["model"] == "arima"]
    assert t.loc["arima", "safety_stock_proxy"] == pytest.approx((g["upper"].sum() - g["forecast"].sum()))


def frame():
    # Two stores, one model; store B has two rows, store A one row.
    return pd.DataFrame({
        "model": ["arima"] * 3,
        "series_key": ["M5|A", "M5|B", "M5|B"],
        "actual": [100.0, 50.0, 80.0],
        "forecast": [90.0, 60.0, 80.0],
        "lower": [95.0, 40.0, 70.0],
        "upper": [110.0, 55.0, 90.0],
        "scale": [10.0, 5.0, 5.0],
    })


def test_acceptance_values_match_hand_calculation():
    v = acceptance_values(frame())["arima"]
    assert v["total_actual_scored"] == 230.0
    assert v["total_forecast_scored"] == 230.0
    assert v["mean_abs_error"] == pytest.approx(20.0 / 3)
    # Store A: |100-90|/10 = 1.0; store B: (10/5 + 0/5)/2 = 1.0; mean of stores = 1.0
    assert v["mase_store_average"] == pytest.approx(1.0)
    # Coverage: A inside [95,110] yes; B row 1 inside [40,55] yes; B row 2 inside [70,90] yes
    assert v["coverage"] == pytest.approx(1.0)


def test_risk_day_counts():
    f = frame()
    f.loc[0, "actual"] = 120.0   # above upper -> stock-out risk day
    f.loc[1, "actual"] = 30.0    # below lower -> overstock risk day
    v = acceptance_values(f)["arima"]
    assert v["stockout_risk_days"] == 1
    assert v["overstock_risk_days"] == 1


def test_store_average_differs_from_pooled_mase():
    f = frame()
    f.loc[2, "actual"] = 100.0   # store B row 2 error 20 -> scaled 4
    v = acceptance_values(f)["arima"]
    pooled = ((f["actual"] - f["forecast"]).abs() / f["scale"]).mean()
    assert v["mase_store_average"] == pytest.approx((1.0 + (2.0 + 4.0) / 2) / 2)
    assert v["mase_store_average"] != pytest.approx(pooled)


def test_week_start_is_monday_and_unique_across_years():
    dim = build_dim_date(pd.date_range("2014-12-25", "2016-01-10", freq="D"))
    assert (dim["week_start"].dt.dayofweek == 0).all()
    assert ((dim["date"] - dim["week_start"]).dt.days.between(0, 6)).all()
    # ISO week 1 occurs in two different years here, but its week_start values differ
    week1 = dim[dim["iso_week"] == 1]["week_start"].unique()
    assert len(week1) == 2


def test_mase_is_mean_over_seeds_of_per_seed_store_average():
    # A-F-8: two seeds, two stores, unequal rows per store. Per seed the store average is taken
    # first; the report's value is the mean of those per-seed values.
    rows = []
    for seed, errs in ((1, {"M5|A": [10.0], "M5|B": [5.0, 15.0]}), (2, {"M5|A": [20.0], "M5|B": [10.0, 10.0]})):
        for key, es in errs.items():
            for e in es:
                rows.append({"model": "ffnn", "seed": seed, "series_key": key, "actual": 100.0,
                             "forecast": 100.0 - e, "lower": 0.0, "upper": 200.0, "scale": 10.0})
    v = acceptance_values(pd.DataFrame(rows))["ffnn"]
    # seed 1: A = 1.0, B = (0.5 + 1.5) / 2 = 1.0 -> 1.0; seed 2: A = 2.0, B = 1.0 -> 1.5
    assert v["mase_store_average"] == pytest.approx(1.25)
    assert v["n_seeds"] == 2
    # the DAX AVERAGE over a per-store, per-seed fact_metrics table gives the same value
    fact_metrics = pd.DataFrame({"mase": [1.0, 1.0, 2.0, 1.0]})
    assert fact_metrics["mase"].mean() == pytest.approx(v["mase_store_average"])
    # totals are the mean over seeds of the per-seed totals
    assert v["total_actual_scored"] == pytest.approx(300.0)


def test_check_against_report_flags_a_mismatch(tmp_path, monkeypatch):
    from src import config, export_powerbi
    (tmp_path / "tables").mkdir()
    pd.DataFrame({"model": ["ffnn"], "mase": [1.25]}).to_csv(tmp_path / "tables" / "x_test_summary.csv", index=False)
    monkeypatch.setattr(config, "OUTPUT_DIR", tmp_path)
    ok = {"ffnn": {"mase_store_average": 1.25}}
    export_powerbi.check_against_report(ok, "x")
    assert ok["ffnn"]["report_test_mase"] == 1.25
    with pytest.raises(ValueError):
        export_powerbi.check_against_report({"ffnn": {"mase_store_average": 1.3}}, "x")
