# DAX measures (POST-AUDIT revision, 16 November 2026)

Revision for audit findings **A06** (multi-model planning totals), **A08** (inventory wording) and **A31** (observed sales are not unconstrained demand). Pre-audit text is kept in `superseded_pre_audit/dax_measures.md`. The `.pbix` cannot be edited programmatically, so the changes must be applied by hand in Power BI Desktop. The steps are in `MEASURE_CHECKLIST.md`, section B.

Create the measures in a dedicated table, for example with **Enter data**, named `_Measures`.

## What changed and why

| Change | Reason |
|---|---|
| `Seeds` counts seeds only when **one model** is selected. Before, `DISTINCTCOUNT(seed)` over all models gave 6 (labels 0 to 5), which is why the old M5 total was the sum over eight models divided by 6. | A06 |
| Every planning total (sales, bounds, buffer, risk days) returns **BLANK** unless exactly one model and one dataset are selected. A total row in a matrix is therefore blank. Multi-model views show one row per model. | A06, A31 |
| Accuracy measures that pool rows (MAE, RMSE, MAPE, pooled MASE, coverage, width) also need one model. A matrix with models on rows still shows each model. | A06 (mixing models) |
| "Safety Stock Proxy" is renamed **Forecast Buffer above point forecast**. It is the daily gap between the upper 95% bound and the forecast, not a stock policy. | A08 |
| "Stock-out Risk Days" is renamed **Days above upper 95% bound**, and "Overstock Risk Days" is renamed **Days below lower 95% bound**. These count historical exceedances of the interval. They are not observed stock-outs or overstock. | A08 |
| "Actual Sales (scored)" is renamed **Recorded sales (scored)**. The data hold recorded sales, not unconstrained demand. Units differ by dataset (M5 units, Rossmann sales value). | A31 |

## Read these first

| Rule | Explanation |
|---|---|
| Scored days only | Every accuracy and volume measure uses scored days (`fact_forecast[scored] = 1`), the same rule as `src/evaluation.py`. |
| One model and one dataset for planning totals | `Planning Scope OK` is 1 only when `HASONEVALUE ( dim_model[model] )` and `HASONEVALUE ( dim_series[dataset] )` both hold. Otherwise the totals are BLANK, and `Planning Message` tells the user to select one model. |
| Seeds | The network models have five seeds (1 to 5). The statistical models have one (seed 0). Totals are the sum over the selected rows divided by that model's own seed count. `Seeds` is defined only for a single model. |
| Units | M5 values are item units. Rossmann values are sales (turnover) in the source's unstated currency. Do not add or compare the two datasets. |
| Slicers | Measures respond to dataset, store, model and forecast origin/date slicers, except `MASE (store average)`, `RMSE (store average)` and `MAPE % (store average)`. Those read `fact_metrics`, which holds full-test values only (A07, still open). |

## Scope and seed measures

```dax
Model Scope OK =
IF ( HASONEVALUE ( dim_model[model] ), 1, 0 )

Planning Scope OK =
IF ( HASONEVALUE ( dim_model[model] ) && HASONEVALUE ( dim_series[dataset] ), 1, 0 )

Planning Message =
IF (
    [Planning Scope OK] = 1,
    BLANK (),
    "Select one dataset and one model to show planning totals. Use a matrix with models on rows for per-model values."
)

Seeds =
IF ( [Model Scope OK] = 1, DISTINCTCOUNT ( fact_forecast[seed] ) )
```

## Base volume measures (one model and one dataset)

```dax
Actual Sales (scored, recorded) =
IF (
    [Planning Scope OK] = 1,
    DIVIDE ( CALCULATE ( SUM ( fact_forecast[actual] ), fact_forecast[scored] = 1 ), [Seeds] )
)

Forecast Sales (scored) =
IF (
    [Planning Scope OK] = 1,
    DIVIDE ( CALCULATE ( SUM ( fact_forecast[forecast] ), fact_forecast[scored] = 1 ), [Seeds] )
)

Forecast Upper 95% (scored) =
IF (
    [Planning Scope OK] = 1,
    DIVIDE ( CALCULATE ( SUM ( fact_forecast[upper] ), fact_forecast[scored] = 1 ), [Seeds] )
)

Forecast Lower 95% (scored) =
IF (
    [Planning Scope OK] = 1,
    DIVIDE ( CALCULATE ( SUM ( fact_forecast[lower] ), fact_forecast[scored] = 1 ), [Seeds] )
)
```

## Accuracy measures

Python definitions (`src/evaluation.py`, per store, scored days only): MAE = mean |actual - forecast|; RMSE = sqrt(mean (actual - forecast)^2); MAPE = mean |actual - forecast| / actual; MASE = mean |actual - forecast| / scale. The report then averages the per-store values.

```dax
Forecast Error =
[Actual Sales (scored, recorded)] - [Forecast Sales (scored)]

Bias % =
DIVIDE ( [Forecast Sales (scored)] - [Actual Sales (scored, recorded)], [Actual Sales (scored, recorded)] )

MAE =
IF (
    [Model Scope OK] = 1 && HASONEVALUE ( dim_series[dataset] ),
    AVERAGEX (
        FILTER ( fact_forecast, fact_forecast[scored] = 1 ),
        ABS ( fact_forecast[actual] - fact_forecast[forecast] )
    )
)

RMSE =
IF (
    [Model Scope OK] = 1 && HASONEVALUE ( dim_series[dataset] ),
    SQRT (
        AVERAGEX (
            FILTER ( fact_forecast, fact_forecast[scored] = 1 ),
            ( fact_forecast[actual] - fact_forecast[forecast] ) ^ 2
        )
    )
)

MAPE % =
IF (
    [Model Scope OK] = 1,
    AVERAGEX (
        FILTER ( fact_forecast, fact_forecast[scored] = 1 ),
        DIVIDE ( ABS ( fact_forecast[actual] - fact_forecast[forecast] ), fact_forecast[actual] )
    )
)

-- Pooled MASE over the scored days of the current selection (one model).
MASE =
IF (
    [Model Scope OK] = 1,
    AVERAGEX (
        FILTER ( fact_forecast, fact_forecast[scored] = 1 ),
        DIVIDE ( ABS ( fact_forecast[actual] - fact_forecast[forecast] ), fact_forecast[scale] )
    )
)

-- Store-average MASE; equals the report's test MASE (one model at a time).
MASE (store average) =
IF ( [Model Scope OK] = 1, AVERAGE ( fact_metrics[mase] ) )

RMSE (store average) =
IF ( [Model Scope OK] = 1 && HASONEVALUE ( dim_series[dataset] ), AVERAGE ( fact_metrics[rmse] ) )

MAPE % (store average) =
IF ( [Model Scope OK] = 1, AVERAGE ( fact_metrics[mape] ) / 100 )
```

`fact_metrics` holds per-store values over all test origins, so the three store-average measures do not respond to the origin or date slicers (A07).

## Uncertainty measures

```dax
Interval Coverage % =
IF (
    [Model Scope OK] = 1,
    AVERAGEX (
        FILTER ( fact_forecast, fact_forecast[scored] = 1 ),
        IF ( fact_forecast[actual] >= fact_forecast[lower]
             && fact_forecast[actual] <= fact_forecast[upper], 1, 0 )
    )
)

Mean Interval Width =
IF (
    [Model Scope OK] = 1 && HASONEVALUE ( dim_series[dataset] ),
    AVERAGEX (
        FILTER ( fact_forecast, fact_forecast[scored] = 1 ),
        fact_forecast[upper] - fact_forecast[lower]
    )
)
```

## Planning indicators (renamed, A08)

**Forecast Buffer above point forecast** (was "Safety Stock Proxy"): the daily gap between the upper 95% bound and the point forecast, summed over the selected days. It is an interval width, not a safety stock policy and not a 95% bound on a sum.

```dax
Forecast Buffer above point forecast =
IF (
    [Planning Scope OK] = 1,
    [Forecast Upper 95% (scored)] - [Forecast Sales (scored)]
)
```

**Days above upper 95% bound** (was "Stock-out Risk Days"): scored days on which recorded sales exceeded the upper bound. This is a count of historical exceedances. It is not an observed stock-out.

```dax
Days Above Upper 95% Bound =
IF (
    [Planning Scope OK] = 1,
    DIVIDE (
        COUNTROWS (
            FILTER ( fact_forecast, fact_forecast[scored] = 1 && fact_forecast[actual] > fact_forecast[upper] )
        ),
        [Seeds]
    )
)
```

**Days below lower 95% bound** (was "Overstock Risk Days"): scored days on which recorded sales fell below the lower bound. It is not an observed overstock.

```dax
Days Below Lower 95% Bound =
IF (
    [Planning Scope OK] = 1,
    DIVIDE (
        COUNTROWS (
            FILTER ( fact_forecast, fact_forecast[scored] = 1 && fact_forecast[actual] < fact_forecast[lower] )
        ),
        [Seeds]
    )
)
```

**Best Model (MASE):** the model with the lowest store-average MASE in the current filter context. Each candidate is evaluated with `CALCULATE`, so the store-average measure runs for that model.

```dax
Best Model (MASE) =
VAR scores =
    ADDCOLUMNS ( VALUES ( dim_model[model_label] ), "@mase", CALCULATE ( [MASE (store average)] ) )
RETURN
    MAXX ( TOPN ( 1, scores, [@mase], ASC ), dim_model[model_label] )
```

## Checking the measures (test plan TP-07 to TP-13)

`data/acceptance_values.json` (unchanged by this revision) holds reference values per dataset and model, computed in Python from all seeds. `planning_totals.csv` in the new export folder `dashboard/data_planning_fix/` holds the per-model planning totals. It has one row per dataset and model and no combined row.

1. Select one dataset and one model, with all stores and origins.
2. Read `Forecast Sales (scored)`, `Days Above Upper 95% Bound`, `Days Below Lower 95% Bound`, `MASE (store average)` and `Interval Coverage %`.
3. Compare with `planning_totals.csv` (planning columns) and `acceptance_values.json` (accuracy columns). They must agree to rounding.
4. Select two models: all planning measures must show the planning message, not a number, and a matrix with models on rows must show one row per model with no total.
