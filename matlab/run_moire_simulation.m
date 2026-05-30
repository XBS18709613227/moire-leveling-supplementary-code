function results = run_moire_simulation()
%RUN_MOIRE_SIMULATION Generate synthetic Moire images and extract features.
%
% The sweep reproduces the simulation workflow described in the manuscript:
% grating generation, superposition, fringe detection, and phase extraction.

params.radius_m = 0.1;
params.grating_pitch_m = 10e-6;
params.grating_size_m = 2e-3;
params.pixels_per_meter = 1e6;
params.image_size_px = 1400;
params.crossing_angle_deg = 4;

pitch_values = -1:0.02:1;
roll_deg = 0;
results = zeros(numel(pitch_values), 5);

for idx = 1:numel(pitch_values)
    pitch_deg = pitch_values(idx);
    [alpha, beta, moire] = generate_grating(roll_deg, pitch_deg, params);
    features = extract_moire_features(moire);
    results(idx, :) = [roll_deg, pitch_deg, features.slope_deg, features.spacing_px, features.phase_px];

    if idx == 1 || idx == round(numel(pitch_values) / 2) || idx == numel(pitch_values)
        imwrite(alpha, sprintf("alpha_%+.2fdeg.png", pitch_deg));
        imwrite(beta, sprintf("beta_%+.2fdeg.png", pitch_deg));
        imwrite(moire, sprintf("moire_%+.2fdeg.png", pitch_deg));
    end
end

header = "roll_deg,pitch_deg,slope_deg,spacing_px,phase_px";
writematrix(results, "matlab_simulation_results.csv");
fid = fopen("matlab_simulation_results_header.txt", "w");
fprintf(fid, "%s\n", header);
fclose(fid);

figure("Name", "Moire simulation features");
tiledlayout(1, 3);
nexttile; plot(results(:,2), results(:,3), "o-"); grid on;
xlabel("Pitch angle (deg)"); ylabel("Slope angle (deg)");
nexttile; plot(results(:,2), results(:,4), "o-"); grid on;
xlabel("Pitch angle (deg)"); ylabel("Spacing (px)");
nexttile; plot(results(:,2), results(:,5), "o-"); grid on;
xlabel("Pitch angle (deg)"); ylabel("Phase (px)");
exportgraphics(gcf, "matlab_simulation_features.png", "Resolution", 300);
end

