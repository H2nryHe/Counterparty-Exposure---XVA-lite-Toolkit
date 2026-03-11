from __future__ import annotations

from pathlib import Path


def test_key_report_artifacts_exist() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    expected_paths = [
        repo_root / "reports" / "sample_exposure_report.md",
        repo_root / "reports" / "tables" / "exposure_summary.csv",
        repo_root / "reports" / "tables" / "netting_summary.csv",
        repo_root / "reports" / "tables" / "collateral_summary.csv",
        repo_root / "reports" / "tables" / "cva_comparison.csv",
        repo_root / "reports" / "figures" / "exposure_profile.png",
        repo_root / "reports" / "figures" / "netting_impact.png",
        repo_root / "reports" / "figures" / "collateral_impact.png",
    ]

    for path in expected_paths:
        assert path.exists(), f"missing expected report artifact: {path}"
