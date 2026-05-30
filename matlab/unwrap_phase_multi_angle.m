function theta_deg = unwrap_phase_multi_angle(phase_px, period_px, crossing_angles_deg)
%UNWRAP_PHASE_MULTI_ANGLE Resolve wrapped phase using several grating angles.
%
% phase_px and period_px are measured image-unit displacements. They are
% converted to angular phase and angular period using the same constants as
% the original analysis script.

if numel(phase_px) ~= 3 || numel(period_px) ~= 3 || numel(crossing_angles_deg) ~= 3
    error("phase_px, period_px, and crossing_angles_deg must each contain three values.");
end

search_min = -1.1;
search_max = 1.1;
candidate_sets = cell(1, 3);

for i = 1:3
    [base, angular_period] = phase_pixels_to_angle_period(phase_px(i), period_px(i), crossing_angles_deg(i));
    n_min = floor((search_min - base) / angular_period) - 1;
    n_max = ceil((search_max - base) / angular_period) + 1;
    values = [];
    for n = n_min:n_max
        candidate = base + n * angular_period;
        if candidate >= search_min && candidate <= search_max
            values(end + 1) = candidate; %#ok<AGROW>
        end
    end
    candidate_sets{i} = values;
end

best = [];
best_score = inf;
for a = candidate_sets{1}
    for b = candidate_sets{2}
        for c = candidate_sets{3}
            score = (a - b)^2 + (a - c)^2 + (b - c)^2;
            if score < best_score
                best_score = score;
                best = [a, b, c];
            end
        end
    end
end

% Robust fallback for one inconsistent phase reading.
for pair = [1 2; 1 3; 2 3]'
    set_a = candidate_sets{pair(1)};
    set_b = candidate_sets{pair(2)};
    for a = set_a
        for b = set_b
            score = (a - b)^2;
            if score < best_score
                best_score = score;
                best = [a, b];
            end
        end
    end
end

if isempty(best)
    error("No consistent multi-angle tilt candidate was found.");
end
theta_deg = mean(best);
end

function [phase_deg, period_deg] = phase_pixels_to_angle_period(phase_px, period_px, crossing_angle_deg)
constants = containers.Map({4, 5, 7}, {0.1436865747693007, 0.11485616165606109, 0.0820022451804962});
coeff = constants(crossing_angle_deg);
angle_rad = deg2rad(crossing_angle_deg);
scale = (2 + 2 * cos(angle_rad)) / (coeff * cos(angle_rad));
phase_deg = rad2deg((phase_px / 1000000) * scale);
period_deg = rad2deg((period_px / 1000000) * scale);
end
