function [alpha, beta, moire] = generate_grating(roll_deg, pitch_deg, params)
%GENERATE_GRATING Generate alpha, beta, and superimposed Moire images.

N = params.image_size_px;
center = floor(N / 2);
[xx, yy] = meshgrid((1:N) - center, (1:N) - center);

roll = deg2rad(roll_deg);
pitch = deg2rad(pitch_deg);
pitch_px = max(2, params.grating_pitch_m * params.pixels_per_meter);
alpha_pitch = pitch_px * cos(roll);
alpha_length = params.grating_size_m * cos(pitch) * params.pixels_per_meter;

dx = params.radius_m * sin(roll) * params.pixels_per_meter;
dy = params.radius_m * sin(pitch) * params.pixels_per_meter;

alpha_roi = abs(xx - dx) <= alpha_length / 2 & abs(yy - dy) <= alpha_length / 2;
alpha_lines = mod(floor((xx - dx + N) / alpha_pitch), 2) == 0;
alpha = zeros(N, N, "uint8");
alpha(alpha_roi & alpha_lines) = 120;

beta_lines = mod(floor((xx + N) / pitch_px), 2) == 0;
beta0 = zeros(N, N, "uint8");
beta0(beta_lines) = 120;
beta = imrotate(beta0, params.crossing_angle_deg, "bilinear", "crop");

moire = uint8(min(double(alpha) + double(beta), 255));
end

