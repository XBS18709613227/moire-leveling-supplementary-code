# Supplementary Code

Supplementary code and representative result tables for:

**Micro-Level Automatic Leveling System Based on Machine Vision for Graphite Flakes Transfer**

This package contains the custom simulation and image-processing algorithms used for the Moire-fringe based tilt measurement workflow described in the manuscript.

Archived release DOI: https://doi.org/10.5281/zenodo.20459040

## Package Contents

- `matlab/`: MATLAB implementation of grating simulation, Moire feature extraction, tilt estimation, and multi-angle phase unwrapping.
- `python/`: Python/OpenCV implementation of the image-processing workflow and leveling-control helper code used during experimental development.
- `data/`: representative result tables corresponding to the simulation and multi-angle retrieval analysis.
- `docs/algorithm_summary.md`: algorithm workflow and main parameters.
- `RESULTS.md`: result table descriptions and consistency notes.
- `LICENSE`: MIT license for the supplementary code.

## MATLAB Usage

Requires MATLAB with Image Processing Toolbox.

From the package root:

```matlab
addpath("matlab")
results = run_moire_simulation();
```

This generates synthetic grating images, extracts Moire-fringe slope, spacing, and phase, and saves `matlab_simulation_results.csv`.

For uncertainty propagation:

```matlab
summary = uncertainty_monte_carlo();
```

To retrieve an absolute tilt angle from three grating crossing angles:

```matlab
theta = unwrap_phase_multi_angle([P4, P5, P7], [S4, S5, S7], [4, 5, 7]);
```

where `P4`, `P5`, and `P7` are wrapped phase displacements and `S4`, `S5`, and `S7` are the corresponding Moire periods.

## Python Usage

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the synthetic demonstration:

```bash
python python/run_demo.py
```

To summarize the included experimental leveling measurements:

```bash
python python/leveling_control.py
```

The Python code requires OpenCV. If OpenCV is not installed, install the dependencies listed in `requirements.txt`.
