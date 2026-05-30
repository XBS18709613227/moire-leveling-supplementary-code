function theta_deg = estimate_tilt_angle(phase_um, zero_phase_um, radius_mm)
%ESTIMATE_TILT_ANGLE Convert Moire phase displacement to tilt angle.
if nargin < 2
    zero_phase_um = 0;
end
if nargin < 3
    radius_mm = 100;
end
displacement_mm = (phase_um - zero_phase_um) / 1000;
theta_deg = rad2deg(displacement_mm / radius_mm);
end

