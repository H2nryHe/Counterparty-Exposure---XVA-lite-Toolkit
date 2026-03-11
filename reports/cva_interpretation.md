# Simplified Unilateral CVA Interpretation

Formula used:
`CVA ~= (1 - R) * sum_i DF(t_i) * EE(t_i) * DeltaPD_i`

Assumptions:
- Exposure and counterparty default are assumed independent.
- Hazard rate and discount rate are flat and deterministic.
- The framework is unilateral only and omits own default, funding, capital, and FVA/DVA effects.
- wrong-way risk, MPOR, collateral disputes, and settlement frictions are omitted.

Interpretation:
- Netting reduces CVA from 0.1419 to 0.0377, a reduction of about 73.4%, because offsetting positive and negative trade MtMs are aggregated before exposure clipping.
- Collateral reduces CVA further from 0.0377 to 0.0052, a reduction of about 86.1%, by cutting the residual netted EE that survives after threshold, MTA, and call-frequency frictions.
- Differences across scenarios are driven entirely by the EE profile under shared credit and discount assumptions, so the comparison isolates exposure mitigation rather than credit calibration changes.
