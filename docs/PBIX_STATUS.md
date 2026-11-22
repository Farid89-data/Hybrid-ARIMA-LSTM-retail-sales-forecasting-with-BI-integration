# Power BI .pbix status (POST-AUDIT)

Checked 16 to 17 November 2026. The Power BI modeling tools (`powerbi-modeling-mcp`) are **not reachable** in this session (ToolSearch returned no match). The `.pbix` was **not opened, copied or edited**. Every step below is therefore NOT RUN — manual.

Section C of `dashboard/MEASURE_CHECKLIST.md` is not filled. No live-report value was read.

Source of the DAX: `dashboard/dax_measures.md` (POST-AUDIT revision). Create the measures in a table named `_Measures`. Where a step renames a measure, delete or hide the old one after the visuals are repointed.

| Step | Action | Status |
|---|---|---|
| B1 | Create `Model Scope OK`, `Planning Scope OK`, `Planning Message` | NOT RUN — manual |
| B2 | Replace `Seeds` | NOT RUN — manual |
| B3 | Replace `Actual Sales (scored)`, `Forecast Sales (scored)`, `Forecast Upper 95% (scored)`, `Forecast Lower 95% (scored)` (rename first to `Recorded sales (scored)` or change the display label) | NOT RUN — manual |
| B4 | Replace `Stock-out Risk Days` and `Overstock Risk Days` | NOT RUN — manual |
| B5 | Replace `Safety Stock Proxy` | NOT RUN — manual |
| B6 | Add the `[Model Scope OK]` guard to pooled accuracy and interval measures | NOT RUN — manual |
| B7 | Replace `Best Model (MASE)` | NOT RUN — manual |
| B8 | Set model selection on every planning visual and remove unguarded planning cards | NOT RUN — manual |
| B9 | Matrix with `dim_model[model_label]` on rows; confirm total row is blank | NOT RUN — manual |
| B10 | Rename visual titles and axis labels | NOT RUN — manual |
| B11 | Save the `.pbix`; keep the old file as a backup outside the repository | NOT RUN — manual |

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

## Re-test (for the human, after B1 to B11)

Compare with `dashboard/data_planning_fix/planning_totals.csv` and `dashboard/data/acceptance_values.json`. Expected values (from the CSV, not from the live report) for M5 hyb_z: forecast sales 15,346,343.45; days above upper bound 159.6; days below lower bound 64.8. Record what the live report shows in `dashboard/MEASURE_CHECKLIST.md` section C.

## Update 23 November 2026

The route was tried again. Neither the Power BI Modeling tools nor screen-control tools were available in the session, so the `.pbix` in `PowerBI/` was not opened, copied or changed. Steps B1 to B11 remain NOT RUN — manual. Also still to do by hand, as requested: apply `dashboard/theme.json`; set the model and origin slicers to single select on the Forecast and Planning pages; set all text to at least 10 pt; save; export a new `PowerBI/Dashboard.pdf` with the same name; re-extract the page images; update Chapter 4 and Appendix F; fill in section C of `dashboard/MEASURE_CHECKLIST.md` with values read from DAX queries or from the PDF, stating which. Section C is still empty.
