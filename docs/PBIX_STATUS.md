# Power BI .pbix status (POST-AUDIT)

Completed on 23 November 2026. Steps B1 to B11 were applied in Power BI Desktop and the report was re-exported (`PowerBI/Dashboard.pdf`, 23 November 2026). The `.pbix` is not in the repository.

Section C of `dashboard/MEASURE_CHECKLIST.md` records the DAX validation (all 16 dataset and model rows matched) and the values read from the PDF.

Source of the DAX: `dashboard/dax_measures.md` (POST-AUDIT revision). The measures are in the table `_Measures`.

| Step | Action | Status |
|---|---|---|
| B1 | Create `Model Scope OK`, `Planning Scope OK`, `Planning Message` | DONE (23 November 2026) |
| B2 | Replace `Seeds` | DONE (23 November 2026) |
| B3 | Replace `Actual Sales (scored)`, `Forecast Sales (scored)`, `Forecast Upper 95% (scored)`, `Forecast Lower 95% (scored)` (rename first to `Recorded sales (scored)` or change the display label) | DONE (23 November 2026) |
| B4 | Replace `Stock-out Risk Days` and `Overstock Risk Days` | DONE (23 November 2026) |
| B5 | Replace `Safety Stock Proxy` | DONE (23 November 2026) |
| B6 | Add the `[Model Scope OK]` guard to pooled accuracy and interval measures | DONE (23 November 2026) |
| B7 | Replace `Best Model (MASE)` | DONE (23 November 2026) |
| B8 | Set model selection on every planning visual and remove unguarded planning cards | DONE (23 November 2026) |
| B9 | Matrix with `dim_model[model_label]` on rows; confirm total row is blank | DONE (23 November 2026) |
| B10 | Rename visual titles and axis labels | DONE (23 November 2026) |
| B11 | Save the `.pbix`; keep the old file as a backup outside the repository | DONE (23 November 2026) |

## DAX to paste

### B1 — scope measures and message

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
```

### B2 — Seeds (one model only)

```dax
Seeds =
IF ( [Model Scope OK] = 1, DISTINCTCOUNT ( fact_forecast[seed] ) )
```

### B3 — planning totals

```dax
Recorded sales (scored) =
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

### B4 — risk-day counts (renamed)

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

### B5 — forecast buffer (renamed from Safety Stock Proxy)

```dax
Forecast Buffer above point forecast =
IF (
    [Planning Scope OK] = 1,
    [Forecast Upper 95% (scored)] - [Forecast Sales (scored)]
)
```

### B6 — model guard on pooled measures

Add `[Model Scope OK] = 1` (and `HASONEVALUE ( dim_series[dataset] )` where the measure is a sum or interval width). Full definitions are in `dashboard/dax_measures.md`, sections "Accuracy measures" and "Uncertainty measures". Key lines:

```dax
MAE =
IF (
    [Model Scope OK] = 1 && HASONEVALUE ( dim_series[dataset] ),
    AVERAGEX (
        FILTER ( fact_forecast, fact_forecast[scored] = 1 ),
        ABS ( fact_forecast[actual] - fact_forecast[forecast] )
    )
)

Interval Coverage % =
IF (
    [Model Scope OK] = 1,
    AVERAGEX (
        FILTER ( fact_forecast, fact_forecast[scored] = 1 ),
        IF ( fact_forecast[actual] >= fact_forecast[lower]
             && fact_forecast[actual] <= fact_forecast[upper], 1, 0 )
    )
)
```

### B7 — Best Model (MASE)

```dax
Best Model (MASE) =
VAR scores =
    ADDCOLUMNS ( VALUES ( dim_model[model_label] ), "@mase", CALCULATE ( [MASE (store average)] ) )
RETURN
    MAXX ( TOPN ( 1, scores, [@mase], ASC ), dim_model[model_label] )
```

### B8–B10 — visuals (no DAX)

- Planning cards and tables: page or visual filter so that one model and one dataset are selected, or show `[Planning Message]` in a card.
- Per-model planning values: matrix with `dim_model[model_label]` on rows. The total row must be blank for planning measures; if it is not, the total-row setting or a measure is still unguarded.
- Titles and axis labels: "Safety stock" becomes "Forecast buffer above point forecast"; "Stock-out risk" becomes "Days above upper 95% bound"; "Overstock risk" becomes "Days below lower 95% bound".

## Re-test (done; see the checklist)

Compare with `dashboard/data_planning_fix/planning_totals.csv` and `dashboard/data/acceptance_values.json`. Expected values (from the CSV, not from the live report) for M5 hyb_z: forecast sales 15,346,343.45; days above upper bound 159.6; days below lower bound 64.8. Record what the live report shows in `dashboard/MEASURE_CHECKLIST.md` section C.

## Completed (23 November 2026)

- The guard measures (Model Scope OK, Planning Scope OK, Planning Message) were added and Seeds was guarded.
- The planning measures and the pooled accuracy measures were guarded, so they are blank unless one model (and, for planning totals, one dataset) is selected.
- The colour measures were set to the Okabe-Ito palette.
- Titles and columns were renamed (forecast buffer, days above band, days below band).
- The Models page origin slicer was unsynced and set to All.
