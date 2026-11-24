"""POST-AUDIT EXPLORATORY sensitivity tests (audit A10, A11, A09) on a small synthetic fixture.

The fixture has known errors, so origin-level aggregation, the origin bootstrap and the horizon buckets
can be checked by hand. No saved forecasts are read.
"""

import numpy as np
import pandas as pd
import pytest

from src import sensitivity_origin as so


def fixture() -> pd.DataFrame:
    """Three origins, two stores, horizons 1..28, scale 10, actual 100.

    Errors are chosen so the origin-level MASEs are easy to verify:
      * hyb (primary), seed 1 error 10 -> MASE 1; seed 2 error 20 -> MASE 2; seed-average MASE 1.5 at every origin.
      * arima (seed 0): error 30, 10, 20 at origins 0, 1, 2 -> MASE 3, 1, 2.
      * lstm (seed 1 only): error 40 at every origin -> MASE 4.
    Expected paired differences hybrid minus arima: -1.5, +0.5, -0.5.
    """
    rows = []
    errors = {
        ("hyb", 1): [10, 10, 10],
        ("hyb", 2): [20, 20, 20],
        ("arima", 0): [30, 10, 20],
        ("lstm", 1): [40, 40, 40],
    }
    for (model, seed), errs in errors.items():
        for origin, err in enumerate(errs):
            for store in ("A", "B"):
                for h in range(1, 29):
                    rows.append({
                        "model": model, "seed": seed, "series_id": store, "origin_index": origin,
                        "origin_date": f"2020-01-{origin + 1:02d}", "horizon": h,
                        "day_index": origin * 28 + h, "actual": 100.0, "forecast": 100.0 - err,
                        "lower": 80.0, "upper": 120.0, "scale": 10.0, "eval": True,
                    })
    return pd.DataFrame(rows)


def test_origin_mase_averages_seeds_within_each_origin():
    t = fixture()
    hyb = so.origin_mase(t, "hyb")
    assert hyb.tolist() == pytest.approx([1.5, 1.5, 1.5])
    lstm = so.origin_mase(t, "lstm")
    assert lstm.tolist() == pytest.approx([4.0, 4.0, 4.0])


def test_paired_difference_is_hybrid_minus_comparator_per_origin():
    table = so.paired_origin_table(fixture(), "hyb", comparators=("arima",))
    assert table.sort_values("origin_index")["diff_primary_minus_comparator"].tolist() == pytest.approx(
        [-1.5, 0.5, -0.5])
    assert table["comparator"].unique().tolist() == ["arima"]
    assert len(table) == 3  # one row per origin, not per store, horizon or seed


def test_store_average_is_taken_within_origin_before_comparison():
    # Two stores with unequal errors in one origin: store A MASE 1, store B MASE 3 -> origin MASE 2.
    rows = []
    for store, err in (("A", 10.0), ("B", 30.0)):
        for h in range(1, 29):
            rows.append({"model": "m", "seed": 1, "series_id": store, "origin_index": 0,
                         "origin_date": "2020-01-01", "horizon": h, "day_index": h, "actual": 100.0,
                         "forecast": 100.0 - err, "lower": 0.0, "upper": 200.0, "scale": 10.0, "eval": True})
    origin = so.origin_store_mase(pd.DataFrame(rows), "m", 1)
    assert origin.loc[0] == pytest.approx(2.0)


def test_unscored_days_are_excluded_from_origin_mase():
    t = fixture()
    t.loc[(t["model"] == "hyb") & (t["origin_index"] == 0), "eval"] = False
    # Only origin 0 changes to NaN (no scored rows); the other origins keep their values.
    hyb = so.origin_mase(t, "hyb").reindex([0, 1, 2])
    assert np.isnan(hyb.iloc[0])
    assert hyb.iloc[1] == pytest.approx(1.5)


def test_bootstrap_interval_resamples_origins_and_contains_mean():
    values = np.array([-1.5, 0.5, -0.5])
    lo, hi = so.bootstrap_mean_ci(values, reps=5000, seed=1)
    assert lo <= values.mean() <= hi
    assert min(values) <= lo and hi <= max(values)


def test_bootstrap_is_reproducible_with_a_fixed_seed():
    values = np.array([-1.5, 0.5, -0.5, -2.0])
    assert so.bootstrap_mean_ci(values, reps=2000, seed=7) == so.bootstrap_mean_ci(values, reps=2000, seed=7)


def test_bootstrap_on_constant_values_is_degenerate():
    lo, hi = so.bootstrap_mean_ci(np.full(5, 0.25), reps=500, seed=3)
    assert lo == pytest.approx(0.25) and hi == pytest.approx(0.25)


def test_summary_uses_origins_as_the_unit():
    summary = so.summarise_paired(so.paired_origin_table(fixture(), "hyb", comparators=("arima",)))
    row = summary.iloc[0]
    assert row["n_origins"] == 3  # not 3 origins x 2 stores x 28 horizons x 2 seeds
    assert row["mean_diff_mase"] == pytest.approx(-0.5)
    assert row["primary_better_origins"] == 2 and row["primary_worse_origins"] == 1


def test_sign_counts_ignore_ties_and_non_finite():
    counts = so.sign_counts([-1.0, -2.0, 3.0, 0.0, np.nan])
    assert counts["primary_better_origins"] == 2
    assert counts["primary_worse_origins"] == 1
    assert counts["tied_origins"] == 1


def test_horizon_buckets_cover_1_to_28_and_nothing_else():
    labels = so.horizon_bucket([1, 7, 8, 14, 15, 28, 0, 29])
    assert labels.tolist() == ["h1-7", "h1-7", "h8-14", "h8-14", "h15-28", "h15-28", None, None]


def test_bucket_loss_uses_only_horizons_in_the_bucket():
    t = fixture()
    loss = so.bucket_loss(t, "arima", 0, "h8-14", "absolute")
    # Day indices in the bucket are origin*28 + h for h in 8..14 only.
    expected = {origin * 28 + h for origin in range(3) for h in range(8, 15)}
    assert set(loss.index) == expected
    assert loss.loc[0 * 28 + 8] == pytest.approx(3.0)  # arima origin 0 error 30 / scale 10


def test_horizon_dm_returns_three_buckets_with_holm_over_buckets():
    t = fixture()
    dm = so.horizon_dm(t, "hyb", "arima", "squared")
    # hyb has seeds 1 and 2; arima is paired with each primary seed: 2 seeds x 3 buckets.
    assert len(dm) == 6
    assert set(dm["horizon_bucket"]) == {"h1-7", "h8-14", "h15-28"}
    assert (dm["p_holm_over_buckets"] >= dm["p_value"] - 1e-12).all()
    assert (dm["p_holm_over_buckets"] <= 1.0).all()


def test_horizon_dm_uses_bucket_max_horizon_for_hln():
    dm = so.horizon_dm(fixture(), "hyb", "arima", "squared")
    lookup = dict(zip(dm["horizon_bucket"], dm["hln_h"]))
    assert lookup == {"h1-7": 7, "h8-14": 14, "h15-28": 28}


def test_coverage_table_reports_overall_and_bucket_coverage():
    t = fixture()
    # Make every 'arima' row fall outside its interval on horizons 15-28, so that bucket has zero coverage.
    t.loc[(t["model"] == "arima") & (t["horizon"] >= 15), "actual"] = 200.0
    cov = so.coverage_table(t).set_index("model")
    assert cov.loc["arima", "h15-28"] == pytest.approx(0.0)
    assert cov.loc["arima", "h1-7"] == pytest.approx(1.0)
    assert cov.loc["arima", "nominal"] == pytest.approx(0.95)


def test_output_header_marks_the_analysis_as_post_audit_exploratory():
    text = so.header_lines("unit test")
    assert "POST-AUDIT EXPLORATORY" in text
    assert text.startswith("# POST-AUDIT EXPLORATORY")


def test_csv_writer_puts_header_first_and_keeps_table_readable(tmp_path):
    frame = pd.DataFrame({"a": [1, 2]})
    path = tmp_path / "x.csv"
    so._write_csv(frame, path, "unit")
    assert path.read_text(encoding="utf-8").splitlines()[0].startswith("# POST-AUDIT EXPLORATORY")
    back = pd.read_csv(path, comment="#")
    assert back["a"].tolist() == [1, 2]
