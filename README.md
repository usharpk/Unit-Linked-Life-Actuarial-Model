# Regular Premium Unit-Linked Actuarial Cashflow Model

## 1. Project Overview

A Python-based actuarial cashflow projection model for a regular premium unit-linked life insurance product.

The model projects unit fund values, non-unit cashflows, policy charges, death strain and deterministic profit on death over a configurable projection period.

The calculation engine has been developed using a modular, function-based approach, with structured model inputs, reusable calculation functions, automated validation tests and investment return sensitivity analysis.

## 2. Model Features

- Configurable product specifications and actuarial assumptions using Python dataclasses.
- Multi-period unit fund and non-unit cashflow projections.
- Premium allocation and bid-offer spread calculations.
- Sum at risk and mortality charge calculations.
- Unit and non-unit investment growth.
- Fund management charges and management expenses.
- Death strain and deterministic profit on death.
- Investment return sensitivity analysis.
- Automated numerical validation and regression testing using pytest.
- Structured model outputs using Pandas DataFrames.
- Excel export of model assumptions and projection results.

## 3. Actuarial Methodology

### Unit Fund Projection

The unit fund is projected annually using the following calculation sequence:

1. Calculate allocated premium after allowing for the allocation rate and bid-offer spread.
2. Calculate the sum at risk.
3. Deduct the mortality charge at the start of the year.
4. Calculate investment growth on the remaining unit fund.
5. Deduct the fund management charge at the end of the year.
6. Calculate the closing unit fund.

The closing unit fund in each projection year becomes the opening unit fund in the subsequent year.

### Non-Unit Cashflow Projection

The non-unit cashflows incorporate:

- Premium less cost of allocation.
- Mortality charge income.
- Non-unit investment growth.
- Fund management charge income.
- Management expenses.
- Death strain.

The death benefit is defined as the higher of the sum assured and the closing unit fund.

Death strain represents the additional amount payable by the insurer over and above the unit fund.

**Profit on Death = Non-Unit Cashflow at End of Year − Death Strain**

## 4. Model Assumptions

The base model uses the following illustrative assumptions:

| Assumption | Value |
|---|---:|
| Annual premium | £1,000 |
| Sum assured | £2,000 |
| Premium allocation rate | 90% |
| Bid-offer spread | 5% |
| Mortality charge rate | 1% of sum at risk |
| Unit investment return | 10.5% p.a. |
| Fund management charge | 0.5% p.a. |
| Non-unit investment return | 6% p.a. |
| Annual management expenses | £12 |
| Projection period | 5 years |

All assumptions can be modified through the ModelInputs dataclass without changing the underlying calculation functions.

## 5. Python Implementation

The model is organised into three core functions:

| Function | Description |
|---|---|
| calculate_unit_fund() | Calculates annual unit fund cashflows and closing fund value |
| calculate_non_unit_fund() | Calculates annual non-unit cashflows, death strain and profit on death |
| run_projection() | Coordinates the multi-period projection and returns structured DataFrames |

The model uses dictionaries to transfer calculated values between functions, avoiding unnecessary recalculation and improving calculation traceability.

The reusable projection engine supports multiple sets of assumptions without modifying the core calculation logic.

## 6. Model Validation and Automated Testing

The model has been numerically reconciled against a simplified ST2/SP2 unit-linked actuarial exercise, with adjustments for the excluded expense assumptions.

Automated validation has been implemented using pytest, covering:

- Allocated premium
- Mortality charge
- Closing unit fund
- Non-unit cashflows
- Profit on death
- Five-year projection
- Zero fund management charge
- Zero investment return
- Zero sum at risk
- Unit fund roll-forward

**Validation result: All 10 automated tests passed.**

Selected first-year benchmark results:

| Calculation | Expected Result |
|---|---:|
| Allocated premium | £855.00 |
| Mortality charge | £11.45 |
| Closing unit fund | £927.46 |
| Non-unit cashflow before claims | £158.50 |
| Death strain | £1,072.54 |
| Profit on death | −£914.04 |

## 7. Sensitivity Analysis

Investment return sensitivity analysis is implemented by running the same calculation engine under five alternative economic scenarios.

| Scenario | Investment Return | Year 5 Closing Unit Fund |
|---|---:|---:|
| Stress | −5.0% | £3,610.61 |
| Low | 3.0% | £4,588.42 |
| Moderate | 5.0% | £4,866.94 |
| Base | 10.5% | £5,711.54 |
| High | 15.0% | £6,496.05 |

The sensitivity analysis demonstrates the impact of investment returns on unit fund accumulation, death strain and profit on death.

## 8. Technologies Used

- Python
- Pandas
- Dataclasses
- pytest
- openpyxl
- Visual Studio Code
- GitHub

## 9. Project Structure

| File | Description |
|---|---|
| UL_Model.py | Core actuarial calculation and projection engine |
| test_UL_Model.py | Automated validation and regression tests |
| UL_Sensitivity_Analysis.py | Investment return sensitivity analysis |
| UL_Model_Results.xlsx | Base model assumptions and projection results |
| UL_Sensitivity_Results.xlsx | Sensitivity analysis results |
| requirements.txt | Python library dependencies |
| README.md | Model documentation |

## 10. Running the Model

Install the required Python libraries:

`python -m pip install -r requirements.txt`

Run the base actuarial model:

`python UL_Model.py`

Execute automated validation tests:

`python -m pytest test_UL_Model.py -v`

Run investment return sensitivity analysis:

`python UL_Sensitivity_Analysis.py`

## 11. Model Limitations and Future Enhancements

The current version is a simplified deterministic actuarial projection model.

The following assumptions and features are excluded from the current implementation:

- Initial expense charges and acquisition expenses.
- Termination expenses.
- Probability-weighted mortality and lapse decrements.
- Expected profit emergence.
- Present value of future profits.
- Monthly cashflow projections.

Profit on death represents the annual profit conditional on death occurring at the end of the respective projection year, rather than cumulative or probability-weighted expected profit.

Future enhancements may include multiple decrement modelling, expected profit testing, discounted profit projections, additional sensitivity scenarios and portfolio-level modelling.

## 12. Project Purpose

This project demonstrates the application of Python programming, actuarial modelling, model validation and software development principles to life insurance cashflow projections.

The Python implementation was developed as a personal actuarial modelling portfolio project and is intended for demonstration and educational purposes.