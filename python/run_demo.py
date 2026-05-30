from pathlib import Path

from moire_leveling import SimulationConfig, extract_fringe_features, generate_grating_pair, save_image


def main() -> None:
    out_dir = Path("demo_output")
    config = SimulationConfig(pitch_deg=0.5, roll_deg=0.0, crossing_angle_deg=4.0)
    alpha, beta, moire = generate_grating_pair(config)
    features = extract_fringe_features(moire)

    save_image(out_dir / "alpha_grating.png", alpha)
    save_image(out_dir / "beta_grating.png", beta)
    save_image(out_dir / "moire_pattern.png", moire)

    print("Extracted Moire features")
    print(f"  slope_deg  = {features.slope_deg:.6f}")
    print(f"  spacing_px = {features.spacing_px:.6f}")
    print(f"  phase_px   = {features.phase_px:.6f}")
    print(f"  line_count = {features.line_count}")


if __name__ == "__main__":
    main()

