# Counterparty Exposure / XVA-lite Toolkit

## Objective

This repository demonstrates a simplified counterparty exposure workflow suitable for portfolio and interview discussion:

1. simulate future market states,
2. map those states into pathwise future mark-to-market values,
3. compute exposure profiles,
4. quantify the effect of netting and collateral, and
5. translate the resulting expected exposure into a simplified unilateral CVA-style metric.

The project is intentionally educational rather than production-grade. The emphasis is on transparent formulas, auditable code paths, and clear interpretation of what drives the outputs.

## Scope Of This Report

This report summarizes the current end-to-end example generated from the checked-in configs and artifacts:

- Simulation config: [`../configs/simulation_gbm_example.yaml`](../configs/simulation_gbm_example.yaml)
- Single-trade exposure config: [`../configs/exposure_example.yaml`](../configs/exposure_example.yaml)
- Netting example: [`../configs/netting_example.yaml`](../configs/netting_example.yaml)
- Collateral example: [`../configs/collateral_example.yaml`](../configs/collateral_example.yaml)
- CVA example: [`../configs/xva_example.yaml`](../configs/xva_example.yaml)

## Simulation Assumptions

The current market-factor layer uses a one-factor geometric Brownian motion (GBM) process for an equity-style underlying:

- Initial spot: `100.0`
- Drift: `3.0%`
- Volatility: `22.0%`
- Horizon: `1.0` year
- Time steps: `52`
- Monte Carlo paths: `2,000`
- Random seed: `7`

This is a deliberately simple driver chosen to support an exposure analytics MVP. It is not intended to represent a realistic joint market model for an XVA desk.

Generated diagnostics:

- Path plot: [`figures/gbm_sample_paths.png`](./figures/gbm_sample_paths.png)
- Path snapshot: [`tables/gbm_path_snapshot.csv`](./tables/gbm_path_snapshot.csv)
- Terminal summary: [`tables/gbm_terminal_summary.csv`](./tables/gbm_terminal_summary.csv)

The sample run produced a terminal mean of approximately `102.97` and a terminal standard deviation of approximately `23.26`.

## Trade Valuation Setup

The current valuation layer is intentionally simplified. Until a dedicated trade module is added, the report uses illustrative forward-style pathwise MtM formulas of the form:

`V_t = N * (S_t - K * exp(-r * (T - t)))`

where:

- `S_t` is the simulated underlying level,
- `K` is the strike,
- `r` is a flat discount rate, and
- `N` is the trade notional/sign.

This gives a transparent source of positive and negative future MtM values without claiming production valuation realism.

### Single-Trade Exposure Example

The standalone exposure example uses one fair-at-inception long forward:

- Trade type: illustrative long forward
- Strike: `101.0050`
- Discount rate: `1.0%`
- Notional: `1.0`

### Netting / Collateral Portfolio Example

The multi-trade example contains three forward-style trades in one netting set:

| Trade | Notional | Strike | Role |
| --- | ---: | ---: | --- |
| `long_core_forward` | `1.00` | `101.0050` | Core long exposure |
| `short_offset_forward` | `-0.75` | `99.0` | Offset trade that creates netting benefit |
| `long_high_strike_forward` | `0.55` | `107.0` | Residual positive convexity-like exposure |

## Exposure Metrics

Future exposure is defined throughout as positive future MtM only:

`Exposure_t = max(MtM_t, 0)`

The implemented metrics are:

- EE: expected exposure at each time bucket
- EPE: time-averaged EE over the horizon
- PFE: pathwise exposure quantile at each time bucket

Primary artifacts:

- Exposure figure: [`figures/exposure_profile.png`](./figures/exposure_profile.png)
- Exposure profile table: [`tables/exposure_profile.csv`](./tables/exposure_profile.csv)
- Exposure summary table: [`tables/exposure_summary.csv`](./tables/exposure_summary.csv)

### Single-Trade Results

For the illustrative single-forward example:

- EPE: `6.27`
- Maximum EE: `10.10`
- Final EE: `10.10`
- Maximum observed exposure: `104.76`
- Maximum PFE 95: `43.10`
- Maximum PFE 99: `67.98`

Interpretation: the profile is monotone-increasing in this setup because the example is a long equity-style forward under positive drift, with exposure only clipped on the downside.

## Netting Comparison

Netting is applied correctly at the MtM level: trade values are summed first, then positive exposure is taken on the portfolio netting set. This is the key accounting rule that makes netting economically meaningful.

Artifacts:

- Netting figure: [`figures/netting_impact.png`](./figures/netting_impact.png)
- Netting profile table: [`tables/netting_profile.csv`](./tables/netting_profile.csv)
- Netting summary table: [`tables/netting_summary.csv`](./tables/netting_summary.csv)
- Trade summary table: [`tables/netting_trade_summary.csv`](./tables/netting_trade_summary.csv)

### Netting Results

| Metric | Sum Of Standalone Trades | Netted Portfolio | Reduction |
| --- | ---: | ---: | ---: |
| EPE | `11.86` | `3.15` | `73.4%` |
| Max EE | `19.57` | `5.96` | `13.61` absolute |
| Max PFE 95 | `85.55` | `29.68` | `55.87` absolute |
| Max PFE 99 | `131.45` | `49.58` | `81.86` absolute |

Interpretation: the offsetting short forward materially reduces positive portfolio exposure once trade-level MtMs are aggregated before clipping. This is the core intuition behind netting-set level CCR measurement.

## Collateral Comparison

The collateral framework is intentionally simplified and models one-way variation margin on the netting set only.

Collateral terms used in the example:

- Threshold: `1.0`
- Minimum transfer amount: `0.5`
- Call interval: every `2` simulation steps
- Initial collateral: `0.0`

Artifacts:

- Collateral figure: [`figures/collateral_impact.png`](./figures/collateral_impact.png)
- Collateral profile table: [`tables/collateral_profile.csv`](./tables/collateral_profile.csv)
- Collateral summary table: [`tables/collateral_summary.csv`](./tables/collateral_summary.csv)

### Collateral Results

| Metric | Uncollateralized Netted | Collateralized | Reduction |
| --- | ---: | ---: | ---: |
| EPE | `3.15` | `0.44` | `86.1%` |
| Max EE | `5.96` | `0.75` | `5.21` absolute |
| Max PFE 95 | `29.68` | `4.97` | `24.71` absolute |
| Max PFE 99 | `49.58` | `7.37` | `42.21` absolute |

The average collateral balance peaks around `5.58`. Residual exposure remains because the setup still allows unsecured threshold, minimum transfer frictions, and discrete rather than continuous margining.

## Simplified Unilateral CVA-Style Results

The current CVA layer uses a flat-hazard-rate unilateral approximation:

`CVA ~= (1 - R) * sum_i DF(t_i) * EE(t_i) * DeltaPD_i`

Credit assumptions:

- Hazard rate: `2.0%`
- Recovery rate: `40.0%`
- Discount rate: `1.0%`

Artifacts:

- CVA comparison table: [`tables/cva_comparison.csv`](./tables/cva_comparison.csv)
- CVA contribution profile: [`tables/cva_profile.csv`](./tables/cva_profile.csv)
- Short interpretation note: [`cva_interpretation.md`](./cva_interpretation.md)

### CVA Comparison

| Scenario | CVA | Peak EE | Reduction Vs Unnetted |
| --- | ---: | ---: | ---: |
| Unnetted | `0.1419` | `19.57` | `0.0%` |
| Netted | `0.0377` | `5.96` | `73.4%` |
| Collateralized | `0.0052` | `0.75` | `96.3%` |

Interpretation:

- Netting lowers CVA because it reduces the EE profile before default probabilities are applied.
- Collateral lowers CVA further because it reduces the residual netted exposure that survives after threshold and MTA frictions.
- In this framework, credit inputs are held fixed across scenarios, so differences in CVA are entirely driven by differences in exposure profiles.

## Limitations

This is not a production XVA engine. Important omissions and simplifications include:

- single-factor GBM market simulation only
- illustrative forward-style MtM formulas rather than full product valuation models
- no wrong-way risk or dependence between exposure and default
- flat hazard rate and flat discounting
- unilateral CVA only; no DVA, FVA, KVA, or MVA
- simplified one-way variation margin only
- no initial margin, MPOR, settlement lag, disputes, haircuts, or collateral asset dynamics
- no calibration to market-observed volatility surfaces, curves, or CDS data

These omissions are intentional at this stage. The current objective is to show the mechanics and interpretation of exposure reduction, not to claim realistic desk-ready XVA numbers.

## Next Steps

Priority extensions that would materially improve realism:

1. Replace the illustrative forward MtM with dedicated trade valuation modules such as European options or simple interest rate swaps.
2. Add richer market dynamics, including rate processes and multi-factor setups.
3. Extend collateral logic to include MPOR, settlement lag, and optional initial margin.
4. Add a term-structured hazard-rate or PD curve instead of a flat intensity.
5. Introduce netting and collateral examples across heterogeneous trades rather than one underlying driver.
6. Add a compact dashboard or notebook that reproduces the report from configs.

## Artifact Index

- [`figures/gbm_sample_paths.png`](./figures/gbm_sample_paths.png)
- [`figures/exposure_profile.png`](./figures/exposure_profile.png)
- [`figures/netting_impact.png`](./figures/netting_impact.png)
- [`figures/collateral_impact.png`](./figures/collateral_impact.png)
- [`tables/gbm_terminal_summary.csv`](./tables/gbm_terminal_summary.csv)
- [`tables/exposure_summary.csv`](./tables/exposure_summary.csv)
- [`tables/netting_summary.csv`](./tables/netting_summary.csv)
- [`tables/collateral_summary.csv`](./tables/collateral_summary.csv)
- [`tables/cva_comparison.csv`](./tables/cva_comparison.csv)
