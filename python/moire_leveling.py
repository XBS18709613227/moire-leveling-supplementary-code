"""Moire-fringe simulation and image-processing utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from itertools import combinations, product

import cv2
import numpy as np


@dataclass
class SimulationConfig:
    roll_deg: float = 0.0
    pitch_deg: float = 0.0
    radius_m: float = 0.1
    grating_pitch_m: float = 10e-6
    grating_size_m: float = 2e-3
    crossing_angle_deg: float = 4.0
    image_size_px: int = 1400
    pixels_per_meter: float = 1_000_000.0


@dataclass
class FringeFeatures:
    slope_deg: float
    spacing_px: float
    phase_px: float
    line_count: int


DEFAULT_PHASE_COEFFICIENTS = {
    4.0: 0.1436865747693007,
    5.0: 0.11485616165606109,
    7.0: 0.0820022451804962,
}


def generate_grating_pair(config: SimulationConfig) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Generate alpha, beta, and superimposed Moire images."""
    size = config.image_size_px
    center = size // 2
    roll = np.deg2rad(config.roll_deg)
    pitch = np.deg2rad(config.pitch_deg)

    x = np.arange(size, dtype=np.float32) - center
    y = np.arange(size, dtype=np.float32) - center
    xx, yy = np.meshgrid(x, y)

    pitch_px = max(2.0, config.grating_pitch_m * config.pixels_per_meter)
    alpha_length = config.grating_size_m * np.cos(pitch) * config.pixels_per_meter
    alpha_pitch = pitch_px * np.cos(roll)

    dx = config.radius_m * np.sin(roll) * config.pixels_per_meter
    dy = config.radius_m * np.sin(pitch) * config.pixels_per_meter
    alpha_roi = (np.abs(xx - dx) <= alpha_length / 2) & (np.abs(yy - dy) <= alpha_length / 2)
    alpha_lines = (np.floor((xx - dx + size) / alpha_pitch) % 2) == 0
    alpha = np.zeros((size, size), np.uint8)
    alpha[alpha_roi & alpha_lines] = 120

    beta = np.zeros_like(alpha)
    beta[(np.floor((xx + size) / pitch_px) % 2) == 0] = 120
    matrix = cv2.getRotationMatrix2D((center, center), config.crossing_angle_deg, 1.0)
    beta = cv2.warpAffine(beta, matrix, (size, size), flags=cv2.INTER_LINEAR)

    moire = cv2.add(alpha, beta)
    return alpha, beta, moire


def preprocess_moire(image: np.ndarray) -> np.ndarray:
    """Enhance and binarize a Moire image for fringe extraction."""
    if image.ndim == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    image = cv2.equalizeHist(image.astype(np.uint8))
    blurred = cv2.GaussianBlur(image, (5, 5), 0)
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
    return binary


def locate_square_roi(image: np.ndarray) -> tuple[np.ndarray, tuple[int, int, int, int]]:
    """Locate and crop the largest square-like grating region."""
    if image.ndim == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    binary = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 301, 2
    )
    binary = cv2.bitwise_not(binary)
    kernel = cv2.getStructuringElement(cv2.MORPH_CROSS, (5, 5))
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=4)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        raise ValueError("No grating ROI contour was found.")
    contour = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(contour)
    return gray[y : y + h, x : x + w], (x, y, w, h)


def extract_fringe_features(image: np.ndarray, min_area: int = 8) -> FringeFeatures:
    """Extract fringe slope, spacing, and phase from a Moire image."""
    binary = preprocess_moire(image)
    count, _, stats, centroids = cv2.connectedComponentsWithStats(binary, connectivity=8)
    points = []
    for idx in range(1, count):
        if stats[idx, cv2.CC_STAT_AREA] >= min_area:
            points.append(tuple(centroids[idx]))
    if len(points) < 6:
        return extract_fringe_features_hough(binary)

    points_array = np.array(points, dtype=np.float32)
    xs = np.sort(points_array[:, 0])
    gaps = np.diff(xs)
    typical_gap = np.median(gaps[gaps > 1]) if np.any(gaps > 1) else 20.0
    bins = np.round(points_array[:, 0] / max(typical_gap * 3, 20)).astype(int)

    lines = []
    for bin_id in np.unique(bins):
        cluster = points_array[bins == bin_id]
        if len(cluster) < 2:
            continue
        vx, vy, x0, y0 = cv2.fitLine(cluster, cv2.DIST_L2, 0, 0.01, 0.01).flatten()
        slope = float(vy / vx) if abs(vx) > 1e-9 else np.inf
        x_at_mid = float(x0 + (image.shape[0] / 2 - y0) * vx / vy) if abs(vy) > 1e-9 else float(x0)
        lines.append((x_at_mid, slope))

    if len(lines) < 3:
        return extract_fringe_features_hough(binary)
    lines.sort(key=lambda item: item[0])
    xs_mid = np.array([line[0] for line in lines], dtype=np.float64)
    slopes = np.array([line[1] for line in lines], dtype=np.float64)
    return FringeFeatures(
        slope_deg=float(np.rad2deg(np.arctan(np.median(slopes)))),
        spacing_px=float(np.mean(np.diff(xs_mid))),
        phase_px=float(xs_mid[0]),
        line_count=len(lines),
    )


def extract_fringe_features_hough(image: np.ndarray) -> FringeFeatures:
    """Fallback fringe extraction based on probabilistic Hough line fitting."""
    if image.ndim == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(image, 50, 150)
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=80,
        minLineLength=max(60, image.shape[0] // 12),
        maxLineGap=30,
    )
    if lines is None:
        raise ValueError("No stable Moire fringe lines were detected.")

    mid_y = image.shape[0] / 2.0
    line_items = []
    for x1, y1, x2, y2 in lines.reshape(-1, 4):
        if x2 == x1:
            continue
        slope = (y2 - y1) / (x2 - x1)
        if abs(slope) < 1.0:
            continue
        x_mid = x1 + (mid_y - y1) / slope
        if 0 <= x_mid <= image.shape[1]:
            line_items.append((float(x_mid), float(slope)))

    if len(line_items) < 3:
        raise ValueError("Too few stable Moire fringe lines were fitted.")

    xs = np.array([item[0] for item in line_items], dtype=float)
    slopes = np.array([item[1] for item in line_items], dtype=float)
    groups: list[list[int]] = []
    for idx in np.argsort(xs):
        if not groups:
            groups.append([int(idx)])
            continue
        last_center = float(np.mean(xs[groups[-1]]))
        if abs(xs[idx] - last_center) > 25:
            groups.append([int(idx)])
        else:
            groups[-1].append(int(idx))

    centers = []
    fitted_slopes = []
    for group in groups:
        if len(group) < 2:
            continue
        centers.append(float(np.median(xs[group])))
        fitted_slopes.append(float(np.median(slopes[group])))

    if len(centers) < 3:
        raise ValueError("Too few grouped Moire fringe lines were fitted.")

    centers = np.array(sorted(centers), dtype=float)
    fitted_slopes = np.array(fitted_slopes, dtype=float)
    return FringeFeatures(
        slope_deg=float(np.rad2deg(np.arctan(np.median(fitted_slopes)))),
        spacing_px=float(np.mean(np.diff(centers))),
        phase_px=float(centers[0]),
        line_count=int(len(centers)),
    )


def estimate_tilt_angle(phase_um: float, zero_phase_um: float = 0.0, radius_mm: float = 100.0) -> float:
    """Convert phase displacement to tilt angle in degrees."""
    displacement_mm = (phase_um - zero_phase_um) / 1000.0
    return float(np.rad2deg(displacement_mm / radius_mm))


def phase_pixels_to_angle_period(
    phase_px: float,
    period_px: float,
    crossing_angle_deg: float,
    coefficients: dict[float, float] | None = None,
) -> tuple[float, float]:
    """Convert wrapped phase and Moire period to angular phase and period.

    This matches the conversion used in the original analysis workflow.
    """
    coefficients = coefficients or DEFAULT_PHASE_COEFFICIENTS
    coeff = coefficients[float(crossing_angle_deg)]
    angle_rad = np.deg2rad(crossing_angle_deg)
    scale = (2.0 + 2.0 * np.cos(angle_rad)) / (coeff * np.cos(angle_rad))
    phase_deg = np.rad2deg((phase_px / 1_000_000.0) * scale)
    period_deg = np.rad2deg((period_px / 1_000_000.0) * scale)
    return float(phase_deg), float(period_deg)


def unwrap_phase_multi_angle(
    phase: np.ndarray,
    period: np.ndarray,
    crossing_angles_deg: np.ndarray | None = None,
    search_range_deg: tuple[float, float] = (-1.1, 1.1),
    robust: bool = True,
) -> float:
    """Resolve phase-order ambiguity using several grating crossing angles.

    If `crossing_angles_deg` is provided, `phase` and `period` are interpreted
    as measured image-unit displacements and converted using the manuscript
    analysis constants. If it is omitted, `phase` and `period` are interpreted
    directly as angular phase and angular period values in degrees.
    """
    phase = np.asarray(phase, dtype=float)
    period = np.asarray(period, dtype=float)
    if crossing_angles_deg is not None:
        crossing_angles_deg = np.asarray(crossing_angles_deg, dtype=float)
        converted = [
            phase_pixels_to_angle_period(p, s, a)
            for p, s, a in zip(phase, period, crossing_angles_deg)
        ]
        phase = np.array([item[0] for item in converted], dtype=float)
        period = np.array([item[1] for item in converted], dtype=float)

    candidate_sets = []
    for base, angular_period in zip(phase, period):
        n_min = int(np.floor((search_range_deg[0] - base) / angular_period)) - 1
        n_max = int(np.ceil((search_range_deg[1] - base) / angular_period)) + 1
        candidates = [
            base + n * angular_period
            for n in range(n_min, n_max + 1)
            if search_range_deg[0] <= base + n * angular_period <= search_range_deg[1]
        ]
        candidate_sets.append(candidates)

    candidate_group_indices = [range(len(candidate_sets))]
    if robust and len(candidate_sets) > 2:
        candidate_group_indices += list(combinations(range(len(candidate_sets)), len(candidate_sets) - 1))

    best_score = np.inf
    best = None
    for group in candidate_group_indices:
        grouped_sets = [candidate_sets[i] for i in group]
        for values in product(*grouped_sets):
            values = np.asarray(values, dtype=float)
            score = float(np.var(values) * len(values))
            if score < best_score:
                best_score = score
                best = values
    if best is None:
        raise ValueError("No consistent multi-angle tilt candidate was found.")
    return float(np.mean(best))


def save_image(path: str | Path, image: np.ndarray) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), image)
