# AGENT_PROMPTS.md
# Counterparty Exposure / XVA-lite Toolkit

## Stage 0 Prompt — Repo Setup
You are helping build a GitHub portfolio project called **Counterparty Exposure / XVA-lite Toolkit**.

Goal:
Create the initial repository skeleton for a Python project that showcases counterparty exposure and simplified XVA-style analytics relevant to quant risk roles.

Requirements:
- Create a clean structure with `src/`, `tests/`, `configs/`, `reports/`, `notebooks/`, and `data/`
- Add `requirements.txt`
- Add a practical `.gitignore`
- Add placeholder files for `README.md`, `PROJECT_SPEC.md`, `TASK_BOARD.md`, and `AGENT_PROMPTS.md`
- Keep the design modular and recruiter-friendly
- Do not implement full business logic yet unless needed for import sanity

Output:
- Show the proposed directory tree
- Create initial placeholder files
- Briefly explain setup choices

Definition of done:
- The repo is ready for incremental implementation
- A fresh environment can install dependencies
- The project already looks like a serious derivatives risk analytics repo

---

## Stage 1 Prompt — Simulation Layer
Continue building the **Counterparty Exposure / XVA-lite Toolkit** repo.

Goal:
Implement the market-factor simulation engine.

Requirements:
- Choose one MVP market model:
  - GBM for equity derivative exposure, or
  - a simple rates process for IRS exposure
- Support configurable number of paths and time steps
- Add random seed control
- Add input validation
- Save example simulation outputs
- Produce at least one plot of simulated paths

Coding requirements:
- Put logic under `src/simulation/`
- Use vectorized implementation where reasonable
- Keep APIs clear and testable
- Add tests for dimensions, reproducibility, and basic sanity

Output:
- Simulation module
- Example config
- Sample plot(s)
- Tests
- Brief explanation of assumptions

Definition of done:
- Simulated paths are reproducible
- Output shapes are correct
- Results are ready for downstream valuation

---

## Stage 2 Prompt — Trade Valuation Along Paths
Continue the repo.

Goal:
Implement future mark-to-market valuation over simulated paths.

Requirements:
- Choose one MVP trade type:
  - European option, or
  - simple interest rate swap
- Compute future trade value at each time step along each path
- Make sign conventions explicit
- Save future MtM outputs in a clear tabular or array format
- Add simple sanity checks and validation examples

Coding requirements:
- Put logic under `src/trades/`
- Keep formulas transparent
- Avoid notebook-only code
- Add pytest coverage for core sanity properties

Output:
- Trade valuation module
- Example trade config
- Future MtM output
- Tests
- Brief explanation of valuation assumptions

Definition of done:
- Future values are computed consistently across paths and time
- Sign conventions are documented
- Outputs can feed directly into exposure calculations

---

## Stage 3 Prompt — Exposure Metrics
Continue the repo.

Goal:
Implement core future exposure analytics.

Requirements:
- Define exposure as positive future MtM only
- Compute EE over time
- Compute EPE
- Compute PFE at one or more confidence levels
- Generate plots for exposure profiles
- Produce a concise exposure summary table

Coding requirements:
- Put logic under `src/exposure/`
- Keep exposure definitions explicit in docstrings/comments
- Add tests for basic identities and sanity checks

Output:
- Exposure module
- EE/EPE/PFE outputs
- Figure(s)
- Summary table
- Tests

Definition of done:
- Exposure metrics are correct and interpretable
- Outputs are report-ready
- The repo now demonstrates real CCR-style analytics

---

## Stage 4 Prompt — Netting
Continue the repo.

Goal:
Implement netting-set exposure aggregation.

Requirements:
- Support multiple trades in one netting set
- Aggregate trade values before positive-part clipping
- Compare standalone exposures vs netted exposure
- Produce tables and at least one figure showing the impact of netting

Coding requirements:
- Put logic under `src/netting/`
- Keep aggregation logic explicit and auditable
- Add tests for aggregation correctness

Output:
- Netting module
- Comparison tables
- Netting impact figure
- Tests

Definition of done:
- Netting is implemented correctly
- Results clearly show why netting matters
- Outputs are suitable for final reporting

---

## Stage 5 Prompt — Collateral Logic
Continue the repo.

Goal:
Implement simplified collateralized exposure analytics.

Requirements:
- Add a simplified collateral framework with configurable inputs such as:
  - threshold
  - minimum transfer amount
  - update frequency or simplified time-step calls
- Compute collateralized exposure
- Compare collateralized vs uncollateralized exposure
- Generate report-friendly tables and plots

Coding requirements:
- Put logic under `src/collateral/`
- Clearly document all simplifications
- Add tests for basic sanity and edge cases

Output:
- Collateral module
- Config files
- Comparison outputs
- Tests
- Short explanation of assumptions

Definition of done:
- Collateral logic reduces exposure sensibly
- Simplifications are clearly stated
- Outputs are ready for reporting

---

## Stage 6 Prompt — Simplified CVA-style Analytics
Continue the repo.

Goal:
Implement a simplified unilateral CVA-style framework.

Requirements:
- Define hazard rate or PD inputs
- Define recovery rate input
- Combine discounted expected exposure with incremental default probabilities
- Compare CVA-style outputs across:
  - unnetted setup
  - netted setup
  - collateralized setup
- Add concise interpretation of what drives the differences

Coding requirements:
- Put logic under `src/xva/`
- Keep the formula transparent
- Be explicit about independence assumptions and what is omitted

Output:
- CVA-style module
- Comparison table
- Short markdown interpretation
- Tests for basic sign/sanity properties

Definition of done:
- CVA-style outputs are coherent
- Impact of netting/collateral is visible
- Assumptions and limitations are clear

---

## Stage 7 Prompt — Reporting
Continue the repo.

Goal:
Create a concise but professional exposure / XVA-lite report.

Requirements:
- Produce a markdown report in `reports/sample_exposure_report.md`
- Include:
  - project objective
  - simulation assumptions
  - trade valuation setup
  - EE / EPE / PFE results
  - netting comparison
  - collateral comparison
  - simplified CVA-style results
  - limitations
  - next steps
- Reference actual generated tables/figures

Important:
- Do not overclaim production realism
- Be explicit about simplifications
- Write in a clear quantitative style

Output:
- Completed markdown report
- Linked tables/figures as needed

Definition of done:
- Someone can understand the project from the report alone
- The report is suitable for GitHub portfolio and interview discussion

---

## Stage 8 Prompt — README Polish
Continue the repo.

Goal:
Turn the repository into a strong GitHub portfolio piece.

Requirements:
- Write a polished `README.md`
- Include:
  - one-paragraph summary
  - why the project matters for counterparty exposure / XVA / derivatives risk roles
  - feature list
  - repo structure
  - setup instructions
  - sample outputs
  - limitations and future work
  - resume-ready bullet ideas
- Make the repo easy to skim for recruiters

Important:
- Optimize for clarity and technical credibility
- Keep it concrete and not generic

Output:
- Updated README
- Suggested figures/screenshots if useful

Definition of done:
- The repository looks intentional and technically mature
- A recruiter can understand the value quickly

---

## Stage 9 Prompt — Testing & CI
Continue the repo.

Goal:
Add engineering discipline and reproducibility.

Requirements:
- Add pytest coverage for core modules
- Add lint/format tooling if appropriate
- Add GitHub Actions CI to run tests on push
- Ensure the project works in a clean environment

Important:
- Keep CI minimal but real
- Prioritize correctness over complexity

Output:
- Test files
- CI workflow
- Brief explanation of coverage

Definition of done:
- Tests pass locally and in CI
- The repo looks robust and professional

---

## Final Integration Prompt
You are now at the integration stage for **Counterparty Exposure / XVA-lite Toolkit**.

Goal:
Review the repository as a whole and make it portfolio-ready.

Tasks:
- Check consistency across modules, configs, tests, notebooks, and reports
- Remove dead code and redundant files
- Ensure naming and APIs are coherent
- Ensure README matches actual outputs
- Ensure report references real figures/tables
- Confirm that the project supports strong resume bullets for CCR / XVA / derivatives risk roles

Output:
- Concise repo review
- Final fixes applied
- Honest remaining limitations

Definition of done:
- The repository is coherent, reproducible, and ready to show employers