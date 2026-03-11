"""Generate example outputs for the GBM simulation module."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from xva_lite_toolkit.simulation import (
    load_gbm_config,
    save_path_plot,
    save_path_snapshot,
    simulate_gbm_paths,
)


def generate_example_outputs(
    config_path: str | Path,
    snapshot_path: str | Path,
    summary_path: str | Path,
    figure_path: str | Path,
) -> dict[str, Path]:
    """Run the example simulation and save recruiter-friendly artifacts."""

    config_file = Path(config_path)
    config = load_gbm_config(config_path)
    result = simulate_gbm_paths(config)
    with config_file.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle) or {}
    reporting = payload.get("reporting", {})

    snapshot_file = save_path_snapshot(
        result,
        snapshot_path,
        max_paths=int(reporting.get("max_snapshot_paths", 25)),
    )

    summary_file = Path(summary_path)
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([result.sample_statistics()]).to_csv(summary_file, index=False)

    figure_file = save_path_plot(
        result,
        figure_path,
        max_paths=int(reporting.get("max_plot_paths", 30)),
    )
    return {
        "snapshot": snapshot_file,
        "summary": summary_file,
        "figure": figure_file,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    generate_example_outputs(
        config_path=repo_root / "configs" / "simulation_gbm_example.yaml",
        snapshot_path=repo_root / "reports" / "tables" / "gbm_path_snapshot.csv",
        summary_path=repo_root / "reports" / "tables" / "gbm_terminal_summary.csv",
        figure_path=repo_root / "reports" / "figures" / "gbm_sample_paths.png",
    )


if __name__ == "__main__":
    main()
