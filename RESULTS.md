# Results Included in This Package

Archived release DOI: https://doi.org/10.5281/zenodo.20459040

## Simulation Result Tables

The source simulation tables are:

- `data/simulation_result_4deg_source.csv`
- `data/simulation_result_5deg_source.csv`
- `data/simulation_result_7deg_source.csv`

Each row has the following columns:

```text
roll_deg, pitch_deg, slope_deg, spacing_px, phase_px
```

The source simulation tables sweep pitch angle from -1 deg to +1 deg at 0.01 deg intervals. The 0.02 deg interval reported in the manuscript can be obtained by taking every second row.

## Multi-Angle Tilt Retrieval Table

The final multi-angle retrieval table is:

- `data/tilt_retrieval_4_5_7deg_continuity_checked.csv`

Its columns are:

```text
P4_px, S4_px, P5_px, S5_px, P7_px, S7_px, retrieved_deg, true_deg
```

This table combines phase and period measurements from 4 deg, 5 deg, and 7 deg grating crossing angles. A continuity check is applied to resolve the fringe-order ambiguity in the simulated sweep.

Summary statistics for `retrieved_deg - true_deg`:

- Mean absolute error: 0.001875 deg.
- RMSE: 0.002262 deg.
- Maximum absolute error: 0.005036 deg.
- Retrieved-vs-true linear fit: slope 0.9971, R2 = 0.999993.
- All 201 rows are within 0.015 deg.

These values support the manuscript conclusion that the phase-based multi-angle method can retrieve tilt angle accurately over the simulated -1 deg to +1 deg range.

## Leveling Performance Measurement Data

The measurement table is:

- `data/leveling_performance_measurements_raw.csv`

It includes the measurement index, initial Moire offset and angle, first-adjustment residual offset and angle, and final residual angle.

Summary statistics for this table:

- Number of measurements: 21.
- Initial mean absolute angle: 0.286714 deg.
- First-adjustment mean absolute angle: 0.029429 deg.
- Final mean absolute angle: 0.003214 deg.

## Uncertainty Analysis

The MATLAB script `matlab/uncertainty_monte_carlo.m` performs Monte-Carlo uncertainty propagation for the phase-to-angle model. By default it uses 5000 samples, matching the manuscript uncertainty-analysis procedure.
