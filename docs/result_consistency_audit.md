# Result Consistency Audit

This note records how the supplementary result tables compare with the manuscript.

## Result Tables in the Package

- `simulation_result_4deg_source.csv`, `simulation_result_5deg_source.csv`, and `simulation_result_7deg_source.csv`: original simulation outputs for 4 deg, 5 deg, and 7 deg grating crossing angles.
- `leveling_performance_measurements_raw.csv`: experimental leveling measurements used for the leveling-performance analysis.
- `tilt_retrieval_4_5_7deg_continuity_checked.csv`: continuity-checked multi-angle retrieval table recommended for submission-level comparison.

## Simulation Matrix

The source simulation tables contain 201 rows from -1 deg to +1 deg at 0.01 deg intervals. The manuscript describes the same sweep range; the 0.02 deg reporting interval can be obtained by taking every second row.

## Moire Feature Trends

For the 4 deg source simulation table:

- Fitted fringe slope is nearly constant across the sweep: 1.6971 deg to 2.0151 deg.
- Fringe spacing is nearly constant: 277.0 px to 287.0 px.
- Unwrapped phase is highly linear with pitch angle: slope 1247.58 px/deg, R2 = 0.999923.

The original analysis scales the 4 deg phase by 0.5 before comparison, giving an effective slope of about 623.79 scaled units/deg. This is consistent with the manuscript statement that phase is the dominant linear observable, with a sensitivity of approximately 625.5 per degree.

For the 5 deg and 7 deg source simulation tables, unwrapped phase also remains highly linear:

- 5 deg: 997.62 px/deg, R2 = 0.999991.
- 7 deg: 710.85 px/deg, R2 = 0.999991.

## Multi-Angle Retrieval

The continuity-checked table uses the known monotonic sweep continuity constraint to resolve fringe-order ambiguity. Its agreement with the true simulation angle is:

- Mean absolute error: 0.001875 deg.
- RMSE: 0.002262 deg.
- Maximum absolute error: 0.005036 deg.
- Linear fit retrieved vs. true: slope 0.9971, R2 = 0.999993.
- All 201 rows are within 0.015 deg.

This continuity-checked table is the recommended table for supporting the manuscript's multi-angle absolute-tilt retrieval claim.
