function summary = uncertainty_monte_carlo(n, seed)
%UNCERTAINTY_MONTE_CARLO Monte-Carlo uncertainty propagation for theta = P/R.
%
% This script corresponds to the manuscript uncertainty analysis. The default
% parameters are representative values for the Moire phase displacement method.

if nargin < 1
    n = 5000;
end
if nargin < 2
    seed = 1;
end
rng(seed);

nominal_phase_um = 0;
phase_std_um = 1.2;
radius_mm = 100;
radius_std_mm = 0.5;
thermal_std_um = 0.5;
calibration_std_um = 0.5;

phase_samples_um = nominal_phase_um ...
    + phase_std_um .* randn(n, 1) ...
    + thermal_std_um .* randn(n, 1) ...
    + calibration_std_um .* randn(n, 1);
radius_samples_mm = radius_mm + radius_std_mm .* randn(n, 1);

theta_rad = (phase_samples_um ./ 1000) ./ radius_samples_mm;
theta_deg = rad2deg(theta_rad);

analytical_std_deg = rad2deg(sqrt(phase_std_um^2 + thermal_std_um^2 + calibration_std_um^2) / 1000 / radius_mm);

summary.n = n;
summary.mean_deg = mean(theta_deg);
summary.std_deg = std(theta_deg);
summary.p95_abs_deg = prctile(abs(theta_deg), 95);
summary.analytical_std_deg = analytical_std_deg;

result_table = table(summary.n, summary.mean_deg, summary.std_deg, ...
    summary.p95_abs_deg, summary.analytical_std_deg, ...
    'VariableNames', {'n', 'mean_deg', 'monte_carlo_std_deg', 'p95_abs_deg', 'analytical_std_deg'});
writetable(result_table, "uncertainty_monte_carlo_summary.csv");
end

