# Counterparty Exposure / XVA-lite Toolkit

`Counterparty Exposure / XVA-lite Toolkit` is a portfolio-oriented Python project that demonstrates a transparent counterparty credit risk workflow: simulate future market states, generate pathwise future mark-to-market values, compute EE / EPE / PFE, quantify netting and collateral effects, and translate the resulting exposure profile into a simplified unilateral CVA-style number. The goal is not to mimic a production XVA stack, but to show strong quantitative risk engineering judgment, clear modeling assumptions, and auditable implementation.

## Why This Project Matters

This repo is aimed at counterparty risk, XVA, derivatives risk, and model validation discussions where it helps to show more than textbook formulas.

- It connects market simulation, future valuation, exposure measurement, netting, collateral, and CVA in one coherent workflow.
- It makes the accounting rules explicit, especially the difference between summing trade exposures and netting trade MtMs before clipping.
- It is structured like a real analytics codebase rather than a notebook-only demo, with config-driven runs, reusable modules, tests, and report artifacts.
- It is deliberately honest about what is simplified, which is important in quant risk roles where overclaiming is a credibility problem.

## What It Currently Does

- Simulates one-factor GBM equity-style market paths with reproducible random seeds.
- Computes pathwise future exposure metrics from future MtM matrices:
  EE, EPE, and PFE at configurable confidence levels.
- Aggregates multiple trades into a netting set before positive-part clipping.
- Applies a simplified CSA-style variation margin framework with threshold, minimum transfer amount, and discrete call frequency.
- Computes a simplified unilateral CVA-style metric using discounted EE, flat hazard-rate default increments, and recovery assumptions.
- Produces report-ready CSV tables, PNG figures, and a markdown memo under [`reports/`](./reports/).

## Example Outputs

The repository already contains generated artifacts and headline results from the current example portfolio.

- Exposure profile figure: [`reports/figures/exposure_profile.png`](./reports/figures/exposure_profile.png)
- Netting impact figure: [`reports/figures/netting_impact.png`](./reports/figures/netting_impact.png)
- Collateral impact figure: [`reports/figures/collateral_impact.png`](./reports/figures/collateral_impact.png)
- Full project memo: [`reports/sample_exposure_report.md`](./reports/sample_exposure_report.md)
- CVA comparison table: [`reports/tables/cva_comparison.csv`](./reports/tables/cva_comparison.csv)

Current illustrative summary:

| Scenario | EPE | Peak EE | CVA |
| --- | ---: | ---: | ---: |
| Single-trade uncollateralized example | `6.27` | `10.10` | n/a |
| Sum of standalone trades | `11.86` | `19.57` | `0.1419` |
| Netted portfolio | `3.15` | `5.96` | `0.0377` |
| Collateralized netted portfolio | `0.44` | `0.75` | `0.0052` |

Interpretation:

- Netting reduces illustrative CVA by about `73%` versus the unnetted setup.
- Collateral reduces illustrative CVA by about `96%` versus the unnetted setup.
- The examples are intentionally simple, but the directional mechanics are visible and interview-ready.

## Repo Structure

```text
.
├── configs/                    # YAML inputs for simulation, exposure, netting, collateral, and CVA examples
├── data/                       # Small reference inputs and placeholders
├── notebooks/                  # Optional exploration layer
├── reports/
│   ├── figures/                # Generated PNG figures
│   ├── tables/                 # Generated CSV tables
│   └── sample_exposure_report.md
├── src/
│   └── xva_lite_toolkit/
│       ├── simulation/         # GBM market-factor simulation
│       ├── exposure/           # EE / EPE / PFE analytics
│       ├── netting/            # Netting-set aggregation
│       ├── collateral/         # Simplified variation margin mechanics
│       ├── xva/                # Simplified unilateral CVA-style analytics
│       ├── trades/             # Reserved for dedicated valuation modules
│       └── utils/
└── tests/                      # Unit tests across all implemented layers
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
pytest
```

## Reproduce The Example Artifacts

```bash
PYTHONPATH=src python -m xva_lite_toolkit.simulation.examples
PYTHONPATH=src python -m xva_lite_toolkit.exposure.examples
PYTHONPATH=src python -m xva_lite_toolkit.netting.examples
PYTHONPATH=src python -m xva_lite_toolkit.collateral.examples
PYTHONPATH=src python -m xva_lite_toolkit.xva.examples
```

Main configs:

- [`configs/simulation_gbm_example.yaml`](./configs/simulation_gbm_example.yaml)
- [`configs/exposure_example.yaml`](./configs/exposure_example.yaml)
- [`configs/netting_example.yaml`](./configs/netting_example.yaml)
- [`configs/collateral_example.yaml`](./configs/collateral_example.yaml)
- [`configs/xva_example.yaml`](./configs/xva_example.yaml)

## Modeling Choices

The code is optimized for clarity and auditability rather than realism-by-default.

- Market model:
  one-factor GBM with fixed drift and volatility.
- Valuation layer:
  current examples use illustrative forward-style MtM formulas while the dedicated trade layer is still intentionally minimal.
- Exposure:
  `Exposure = max(MtM, 0)` with EE, EPE, and PFE computed directly from simulated pathwise values.
- Netting:
  trade MtMs are summed before clipping, which is the correct economic and accounting order.
- Collateral:
  simplified one-way variation margin with threshold, MTA, and fixed call intervals.
- CVA:
  unilateral approximation using `CVA ~= (1 - R) * Σ DF(t_i) * EE(t_i) * ΔPD_i` under independence between exposure and default.

## Technical Credibility Signals

- Package-based layout under [`src/xva_lite_toolkit/`](./src/xva_lite_toolkit)
- Config-driven examples instead of hard-coded notebook cells
- Unit test coverage across simulation, exposure, netting, collateral, and CVA
- Report artifacts written to stable paths under [`reports/`](./reports/)
- Explicit model limitations documented in code, configs, and report narrative

## Limitations

This repository is intentionally not a production XVA engine.

- single-factor market simulation only
- illustrative forward-style MtM formulas instead of full derivatives pricing models
- no wrong-way risk or stochastic credit
- flat hazard rate and flat discounting in the CVA example
- unilateral CVA only; no DVA, FVA, MVA, KVA, or capital treatment
- simplified one-way collateral only
- no initial margin, MPOR, settlement lag, disputes, or collateral asset dynamics

These are conscious scope boundaries, not hidden gaps.

## Future Work

- Add dedicated trade valuation modules such as European options and simple interest rate swaps.
- Extend the simulation layer toward rate-driven or multi-factor market models.
- Add term-structured credit inputs instead of flat hazard rates.
- Add MPOR and settlement lag to the collateral framework.
- Compare multiple portfolios and heterogeneous trade types within the same netting set.
- Add a compact dashboard or notebook that reproduces the markdown report end to end.

## Resume-Ready Bullet Ideas

- Built a Python toolkit for counterparty exposure analytics covering Monte Carlo simulation, EE/EPE/PFE, netting-set aggregation, simplified collateral, and unilateral CVA-style measurement.
- Implemented auditable CCR mechanics showing the impact of netting and CSA-style collateral on exposure and CVA under shared market and credit assumptions.
- Structured the project as a tested, config-driven analytics repository with report-ready figures and tables suitable for portfolio and interview discussion.

## Suggested Screenshots

If you want to make the GitHub page easier to skim, the most useful pinned visuals are:

1. [`reports/figures/netting_impact.png`](./reports/figures/netting_impact.png)
2. [`reports/figures/collateral_impact.png`](./reports/figures/collateral_impact.png)
3. A cropped screenshot of [`reports/sample_exposure_report.md`](./reports/sample_exposure_report.md) showing the netting / collateral / CVA summary tables

## Read More

- Full memo: [`reports/sample_exposure_report.md`](./reports/sample_exposure_report.md)
- CVA interpretation note: [`reports/cva_interpretation.md`](./reports/cva_interpretation.md)
