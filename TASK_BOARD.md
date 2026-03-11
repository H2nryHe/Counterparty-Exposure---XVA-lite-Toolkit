# TASK_BOARD.md
# Counterparty Exposure / XVA-lite Toolkit

## Stage 0 — Repo Setup
### Goal
Create a clean, modular repository for exposure and XVA-style analytics.

### Tasks
- [x] Initialize repo structure
- [x] Add `src/`, `tests/`, `configs/`, `reports/`, `notebooks/`
- [x] Add `requirements.txt`
- [x] Add `.gitignore`
- [x] Add `README.md` stub
- [x] Add `PROJECT_SPEC.md`, `TASK_BOARD.md`, `AGENT_PROMPTS.md`

### Exit Criteria
- [x] Repo structure is stable
- [x] Imports work in a fresh environment
- [x] Repo already looks like a serious derivatives risk project

---

## Stage 1 — Simulation Layer
### Goal
Build the market-factor simulation engine.

### Tasks
- [x] Choose MVP underlying model:
  - [x] GBM for equity
  - [ ] simple rates process
- [x] Implement path simulation
- [x] Support configurable number of paths and time grid
- [x] Add random seed control
- [x] Add parameter validation checks
- [x] Save example simulation outputs

### Outputs
- [x] `src/simulation/`
- [x] example simulation config
- [x] path plot(s)
- [x] tests for dimensions and basic sanity

### Exit Criteria
- [x] Simulated paths are reproducible
- [x] Shapes and parameter handling are correct
- [x] Results are ready for downstream valuation

---

## Stage 2 — Trade Valuation Along Paths
### Goal
Implement future trade valuation over simulated paths.

### Tasks
- [ ] Choose MVP trade type:
  - [ ] interest rate swap
  - [ ] European option
- [ ] Implement pathwise valuation by time step
- [ ] Ensure sign conventions are explicit
- [ ] Save future MtM matrix
- [ ] Add sanity checks and simple validation examples

### Outputs
- [ ] `src/trades/`
- [ ] sample trade config
- [ ] future MtM tensor / table
- [ ] tests for valuation sanity

### Exit Criteria
- [ ] Future values are computed consistently across paths and time
- [ ] Sign conventions are documented
- [ ] Outputs are usable for exposure calculations

---

## Stage 3 — Exposure Metrics
### Goal
Compute standard exposure profiles.

### Tasks
- [x] Implement exposure clipping: `max(MtM, 0)`
- [x] Compute EE over time
- [x] Compute EPE
- [x] Compute PFE at chosen confidence level(s)
- [x] Add plots for exposure profiles
- [x] Create concise summary table

### Outputs
- [x] `src/exposure/`
- [x] EE/EPE/PFE figures
- [x] exposure summary table
- [x] tests for basic exposure identities

### Exit Criteria
- [x] Exposure metrics are computed correctly
- [x] Profiles are visually interpretable
- [x] Outputs are report-ready

---

## Stage 4 — Netting
### Goal
Show the impact of portfolio netting on exposure.

### Tasks
- [x] Implement multi-trade aggregation into a netting set
- [x] Compare standalone trade exposures vs netted exposures
- [x] Save comparison tables
- [x] Add one figure showing exposure reduction under netting

### Outputs
- [x] `src/netting/`
- [x] netting comparison table
- [x] exposure reduction plot
- [x] tests for aggregation logic

### Exit Criteria
- [x] Netting is implemented before positive-part clipping
- [x] Results clearly demonstrate exposure reduction mechanics
- [x] Tables/plots are suitable for final report

---

## Stage 5 — Collateral Logic
### Goal
Implement simplified collateral / margin effects.

### Tasks
- [x] Define collateral config:
  - [x] threshold
  - [x] minimum transfer amount
  - [x] call frequency or simplified periodic update
- [x] Implement collateralized exposure calculation
- [x] Compare collateralized vs uncollateralized exposure
- [x] Save summary outputs
- [x] Add sanity tests

### Outputs
- [x] `src/collateral/`
- [x] collateral config file
- [x] comparison tables/plots
- [x] tests

### Exit Criteria
- [x] Collateral logic reduces exposure in a sensible way
- [x] Simplifications are documented
- [x] Results are report-ready

---

## Stage 6 — Simplified CVA-style Analytics
### Goal
Link exposure profiles to a simplified credit valuation adjustment.

### Tasks
- [x] Define hazard rate / default probability inputs
- [x] Define recovery rate input
- [x] Implement discounted EE aggregation into unilateral CVA-style estimate
- [x] Compare CVA-style values across:
  - [x] no netting
  - [x] netting
  - [x] collateralized setup
- [x] Add table and short interpretation

### Outputs
- [x] `src/xva/`
- [x] CVA comparison table
- [x] markdown summary or figure
- [x] tests for basic sign/sanity properties

### Exit Criteria
- [x] CVA-style output is coherent and interpretable
- [x] Impact of netting/collateral is visible
- [x] Assumptions are clearly documented

---

## Stage 7 — Reporting
### Goal
Produce a concise derivatives risk / exposure report.

### Tasks
- [x] Create markdown report template
- [x] Explain simulation assumptions
- [x] Summarize valuation setup
- [x] Summarize EE / EPE / PFE outputs
- [x] Summarize netting and collateral effects
- [x] Summarize CVA-style outputs
- [x] Add limitations and future work
- [x] Save report in `reports/`

### Outputs
- [x] `reports/sample_exposure_report.md`
- [x] linked tables/figures

### Exit Criteria
- [x] A reviewer can understand the project without reading all source code
- [x] Report is suitable for interviews and GitHub portfolio use

---

## Stage 8 — README Polish
### Goal
Make the repository easy to skim and impressive to recruiters.

### Tasks
- [x] Write concise project summary
- [x] Add feature list
- [x] Add setup instructions
- [x] Add repo structure
- [x] Add sample outputs
- [x] Add business relevance for CCR / XVA / derivatives risk roles
- [x] Add limitations / future work
- [x] Add resume-ready bullets

### Exit Criteria
- [x] README is clear within 2 minutes
- [x] Quant relevance is obvious
- [x] Results are visible without opening notebooks

---

## Stage 9 — Testing & CI
### Goal
Make the repo disciplined and reliable.

### Tasks
- [x] Add pytest suite
- [x] Add formatting/lint config
- [x] Add GitHub Actions CI
- [x] Ensure tests run on push
- [ ] Add optional badge(s)

### Exit Criteria
- [x] CI passes on clean clone
- [x] Core simulation/exposure logic is tested
- [x] Repo looks robust and professional

---

## Nice-to-Have Extensions
- [ ] wrong-way risk toy model
- [ ] multi-factor simulation
- [ ] bilateral CVA/DVA discussion
- [ ] margin period of risk extension
- [ ] public curve proxy input
- [ ] performance optimization
- [ ] mini dashboard

---

## MVP Definition
The MVP is complete when all of the following are true:

- [ ] One simulation engine works
- [ ] One trade valuation engine works along paths
- [ ] EE / EPE / PFE are implemented
- [ ] Netting comparison is implemented
- [ ] Collateralized vs uncollateralized comparison is implemented
- [ ] Simplified unilateral CVA-style output is implemented
- [ ] One markdown report is generated
- [ ] Core tests pass

---

## Resume-Ready Outcome
By the end of MVP, the project should support bullets like:

- [ ] Built a Python counterparty exposure toolkit with Monte Carlo simulation and pathwise derivatives valuation
- [ ] Implemented EE, EPE, and PFE analytics for simulated future exposure profiles
- [ ] Added netting-set aggregation and simplified collateral logic to analyze exposure reduction effects
- [ ] Developed a simplified unilateral CVA-style framework linking exposure dynamics to credit adjustment
