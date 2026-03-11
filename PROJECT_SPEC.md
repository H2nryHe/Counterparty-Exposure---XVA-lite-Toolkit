# PROJECT_SPEC.md
# Counterparty Exposure / XVA-lite Toolkit

## 1. Project Overview

This repository implements a simplified counterparty exposure and XVA-style analytics toolkit in Python.

The goal is to demonstrate practical quantitative skills relevant to:
- Counterparty Credit Risk Quant
- XVA Quant / Derivatives Risk
- Market Risk / Derivatives Risk Analytics
- Model Validation for exposure models
- Quantitative Risk Analyst roles

The project focuses on the core building blocks of exposure analytics:

- simulated future value paths for simple derivatives
- exposure profiles such as EE, EPE, and PFE
- netting set aggregation
- collateral / margin effects
- simplified unilateral CVA-style calculations
- transparent assumptions and testable implementation

This is not intended to be a production XVA engine.
It is a portfolio-quality educational analytics project emphasizing:
- clear methodology
- reproducible simulation
- modular implementation
- honest limitations
- strong financial interpretation

---

## 2. Objectives

The repository should answer the following questions:

1. How does future exposure evolve for a simple derivatives portfolio?
2. How do netting and collateral change exposure profiles?
3. How can we summarize exposure risk through EE, EPE, and PFE?
4. How can we build a simplified CVA-style metric from simulated exposure profiles?
5. What assumptions matter most, and where do simplified exposure models break down?

---

## 3. Core Deliverables

### Deliverable A — Market Simulation Layer
Implement a simulation engine for one or more simple market factors.

Possible MVP choices:
- short-rate or forward-rate style process for simple IRS exposure
- GBM process for equity derivative exposure
- simplified normal or lognormal factor process

The simulation layer must support:
- multiple Monte Carlo paths
- multiple future time steps
- reproducible random seeds
- configurable model parameters

---

### Deliverable B — Trade Valuation Along Paths
Implement future mark-to-market valuation along simulated paths for at least one derivative type.

Recommended MVP choices:
- interest rate swap
- European option
- small portfolio of simple trades

At minimum:
- compute future trade value by time and path
- support positive/negative future value
- expose pathwise future MtM matrix

---

### Deliverable C — Exposure Metrics
Implement core exposure analytics:

- Exposure = max(MtM, 0)
- Expected Exposure (EE)
- Expected Positive Exposure (EPE)
- Potential Future Exposure (PFE)

Optional extensions:
- Effective EE
- Effective EPE
- Expected Negative Exposure (ENE)

The toolkit must produce:
- exposure profiles over time
- summary tables
- clear figures

---

### Deliverable D — Netting & Collateral
Implement simplified netting and collateral logic.

At minimum:
- aggregate multiple trades into a netting set
- compare no-netting vs netting exposure
- compare uncollateralized vs collateralized exposure

Collateral framework may be simplified but must clearly document:
- threshold
- minimum transfer amount
- call frequency
- margin period of risk if included

---

### Deliverable E — Simplified CVA-style Analytics
Implement a simplified unilateral CVA-style measure using:

- discounted expected exposure
- hazard rate / default probability input
- recovery rate assumption

This does not need to be a production-grade CVA stack.
The goal is to show:
- the relationship between exposure and credit adjustment
- the importance of assumptions
- the impact of collateral/netting on CVA-style outputs

---

### Deliverable F — Reporting / Demonstration
Produce at least one concise report artifact explaining:

- model setup
- simulated factors
- product valuation logic
- exposure profiles
- collateral/netting effects
- simplified CVA results
- limitations and next steps

Allowed report formats:
- markdown report
- notebook walkthrough
- HTML summary
- PDF-ready markdown memo

---

## 4. Technical Scope

### In Scope
- Monte Carlo simulation for simple market factors
- future valuation of simple derivatives
- pathwise exposure computation
- netting set aggregation
- simplified collateral logic
- simplified unilateral CVA-style analytics
- plots and tables
- unit tests for core calculations

### Out of Scope (for MVP)
- full production XVA platform
- bilateral CVA/DVA/FVA/MVA/KVA stack
- wrong-way risk calibration in production detail
- CSA legal complexity
- high-performance distributed pricing engine
- realistic enterprise trade representation
- full curve construction stack if already separated into another repo

---

## 5. Data / Inputs

Possible input styles:

### Option A — Fully synthetic parameters
Use transparent toy parameters for:
- rates / equity dynamics
- trade terms
- hazard rate
- recovery rate
- collateral settings

Pros:
- fully reproducible
- easy to test
- easier to explain

### Option B — Hybrid setup
Use public market data or curve proxies for a more realistic starting point, while keeping simplified credit assumptions.

Recommended MVP:
- start with synthetic parameters and deterministic configs
- optional extension adds public market proxies for realism

Required checks:
- parameter validity
- time grid consistency
- shape consistency across simulation outputs
- exposure nonnegativity after clipping
- monotonicity sanity checks where relevant

---

## 6. Methodology

### 6.1 Market Simulation
Implement a simple stochastic process for underlying market factors.

Examples:
- GBM for equity underlying
- normal/lognormal process for rates proxy
- simplified short-rate process

Need:
- path simulation
- time grid
- seed control
- vectorized implementation where possible

---

### 6.2 Future Valuation
For each path and future time:
- compute mark-to-market value of the trade or portfolio
- valuation logic must be explicit and documented
- sign convention must be consistent

---

### 6.3 Exposure Profiles
Define:
- Exposure_t = max(V_t, 0)
- EE_t = E[Exposure_t]
- EPE = time average or weighted average of EE over horizon
- PFE_q(t) = q-quantile of Exposure_t distribution

Confidence levels for PFE:
- 95%
- 99% (optional)

---

### 6.4 Netting
For a netting set:
- aggregate future trade values before positive-part clipping
- compare with trade-level standalone exposures

This should demonstrate why:
- netting reduces exposure
- portfolio structure matters

---

### 6.5 Collateral
Implement a simplified collateral model.

Possible simplified version:
- collateral call at each time step
- threshold
- minimum transfer amount
- posted collateral reduces exposure

Need to document:
- simplifications
- timing assumptions
- why real CSA logic is more complex

---

### 6.6 Simplified CVA
Implement a simplified unilateral CVA-style approximation such as:

CVA ≈ (1 - Recovery) * sum over time of discounted EE_t * incremental default probability

Inputs:
- discount curve or discount factor proxy
- hazard rate or PD term structure
- recovery rate

Need to explain:
- unilateral simplification
- independence assumptions
- lack of full market-credit wrong-way interaction unless explicitly modeled

---

## 7. Evaluation Criteria

The project is successful if it demonstrates:

1. Correct and coherent exposure definitions
2. Clear future value simulation logic
3. Financially sensible netting/collateral comparisons
4. Transparent simplified CVA construction
5. Strong documentation of assumptions and limitations

---

## 8. Suggested Repository Structure

.
├── README.md
├── PROJECT_SPEC.md
├── TASK_BOARD.md
├── AGENT_PROMPTS.md
├── requirements.txt
├── configs/
│   ├── simulation/
│   ├── trades/
│   ├── netting/
│   └── collateral/
├── data/
│   ├── raw/
│   ├── processed/
│   └── artifacts/
├── notebooks/
│   ├── 01_simulation_setup.ipynb
│   ├── 02_trade_valuation_paths.ipynb
│   ├── 03_exposure_profiles.ipynb
│   ├── 04_netting_and_collateral.ipynb
│   └── 05_cva_lite.ipynb
├── src/
│   ├── simulation/
│   ├── trades/
│   ├── exposure/
│   ├── netting/
│   ├── collateral/
│   ├── xva/
│   ├── reporting/
│   └── utils/
├── tests/
│   ├── test_simulation.py
│   ├── test_trade_valuation.py
│   ├── test_exposure.py
│   ├── test_netting.py
│   ├── test_collateral.py
│   └── test_cva.py
└── reports/
    └── sample_exposure_report.md

---

## 9. MVP Milestones

### MVP
- one simple market factor simulator
- one trade valuation engine
- EE / EPE / PFE profiles
- netting comparison
- collateralized vs uncollateralized comparison
- simplified unilateral CVA-style calculation
- one markdown report
- core tests

### V1
- multi-trade portfolio
- more robust collateral settings
- richer PFE analysis
- improved report figures

### V2
- wrong-way risk toy extension
- bilateral adjustment discussion
- multi-factor simulation
- performance optimization
- lightweight dashboard

---

## 10. Resume Value Proposition

This project should let the candidate credibly claim:

- built a Python counterparty exposure toolkit with Monte Carlo simulation, pathwise trade valuation, and EE/EPE/PFE analytics
- implemented netting-set aggregation and simplified collateral logic to compare exposure reduction effects
- developed a simplified unilateral CVA-style framework linking simulated exposure to credit adjustment
- designed modular, reproducible derivatives risk analytics with documented assumptions and validation checks

---

## 11. Non-Negotiables

The repo must have:
- explicit sign conventions
- explicit exposure definitions
- real plots/tables from actual outputs
- at least one report artifact
- tested core formulas
- honest limitations

The repo must avoid:
- pretending to be a full XVA engine
- hand-wavy exposure logic
- unexplained assumptions
- notebook-only spaghetti code
- fake realism without documented modeling choices