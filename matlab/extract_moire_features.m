function features = extract_moire_features(moire)
%EXTRACT_MOIRE_FEATURES Extract slope, spacing, and phase from Moire fringes.

image = adapthisteq(moire);
level = graythresh(image);
binary = imbinarize(image, level);
binary = bwareaopen(binary, 8);
binary = imclose(binary, strel("disk", 2));

props = regionprops(binary, "Centroid", "Area");
centroids = vertcat(props([props.Area] >= 8).Centroid);
if size(centroids, 1) < 6
    error("Too few Moire fringe components were detected.");
end

x = centroids(:, 1);
xs = sort(x);
gaps = diff(xs);
valid_gaps = gaps(gaps > 1);
if isempty(valid_gaps)
    typical_gap = 20;
else
    typical_gap = median(valid_gaps);
end

bin_id = round(x / max(typical_gap * 3, 20));
unique_bins = unique(bin_id);
line_x = [];
line_slope = [];
mid_y = size(moire, 1) / 2;

for i = 1:numel(unique_bins)
    pts = centroids(bin_id == unique_bins(i), :);
    if size(pts, 1) < 2
        continue
    end
    coeff = polyfit(pts(:, 2), pts(:, 1), 1);
    x_mid = polyval(coeff, mid_y);
    line_x(end + 1, 1) = x_mid; %#ok<AGROW>
    line_slope(end + 1, 1) = 1 / coeff(1); %#ok<AGROW>
end

if numel(line_x) < 3
    error("Too few stable fringe lines were fitted.");
end

[line_x, order] = sort(line_x);
line_slope = line_slope(order);

features.slope_deg = rad2deg(atan(median(line_slope)));
features.spacing_px = mean(diff(line_x));
features.phase_px = line_x(1);
features.line_count = numel(line_x);
end

