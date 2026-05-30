"""Leveling control and performance-analysis helpers."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class PIDGains:
    kp: float = 1.0
    ki: float = 0.0
    kd: float = 0.0


class PIDController:
    """Minimal two-axis PID controller for tilt correction."""

    def __init__(self, gains: PIDGains, dt_s: float = 1.0) -> None:
        self.gains = gains
        self.dt_s = dt_s
        self.integral = np.zeros(2, dtype=float)
        self.previous_error = np.zeros(2, dtype=float)

    def update(self, tilt_deg: np.ndarray, target_deg: np.ndarray | None = None) -> np.ndarray:
        if target_deg is None:
            target_deg = np.zeros(2, dtype=float)
        error = np.asarray(target_deg, dtype=float) - np.asarray(tilt_deg, dtype=float)
        self.integral += error * self.dt_s
        derivative = (error - self.previous_error) / self.dt_s
        self.previous_error = error
        return (
            self.gains.kp * error
            + self.gains.ki * self.integral
            + self.gains.kd * derivative
        )


def load_leveling_measurements(path: str | Path) -> np.ndarray:
    """Load the experimental leveling measurement table."""
    return np.genfromtxt(path, delimiter=",", names=True, dtype=None, encoding="utf-8")


def summarize_leveling_performance(path: str | Path) -> dict[str, float]:
    """Summarize initial, first-adjustment, and final residual angles."""
    data = load_leveling_measurements(path)
    initial = np.asarray(data["initial_angle_deg"], dtype=float)
    first = np.asarray(data["first_adjustment_angle_deg"], dtype=float)
    final = np.asarray(data["final_angle_deg"], dtype=float)
    return {
        "n": float(len(data)),
        "initial_mean_abs_deg": float(np.mean(np.abs(initial))),
        "first_adjustment_mean_abs_deg": float(np.mean(np.abs(first))),
        "final_mean_abs_deg": float(np.mean(np.abs(final))),
        "final_max_abs_deg": float(np.max(np.abs(final))),
    }


if __name__ == "__main__":
    table = Path(__file__).resolve().parents[1] / "data" / "leveling_performance_measurements_raw.csv"
    summary = summarize_leveling_performance(table)
    for key, value in summary.items():
        print(f"{key}: {value:.6g}")
