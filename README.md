# Regular Premium Unit-Linked Actuarial Cashflow and Profit Testing Model — Version 2

## 1. Project Overview

A Python-based actuarial cashflow projection and profit-testing model for a regular premium unit-linked endowment assurance product.

The model projects unit fund values, non-unit cashflows, policy charges, death and maturity benefits, probability-weighted 
expected profits, profit signatures and the present value of future profits (PVFP) over a configurable projection period.

The calculation engine has been developed using a modular, function-based approach, with structured model inputs, input 
validation, reusable calculation functions, automated regression testing and investment return sensitivity analysis.

## 2. Model Features

- Configurable product specifications and actuarial assumptions using Python dataclasses.
- Automated model input validation.
- Multi-period unit fund and non-unit cashflow projections.
- Premium allocation and bid-offer spread calculations.
- Sum at risk and mortality charge calculations.
- Unit and non-unit investment growth.
- Fund management charges and management expenses.
- Death benefit, death strain and maturity benefit calculations.
- Mortality, survival and in-force probability projections.
- Profit on death and profit on survival calculations.
- Probability-weighted expected profit and annual profit signatures.
- Present Value of Future Profits (PVFP).
- Investment return sensitivity analysis incorporating expected profit and PVFP.
- Automated numerical validation, regression testing and input validation using pytest.
- Reusable pytest fixtures and parameterised testing.
- Structured model outputs using Pandas DataFrames.
- Excel export of model assumptions, cashflow projections and profit-testing results.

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

### Profit Testing

Profit testing is performed annually, allowing for mortality and survival probabilities and the opening in-force probability.

The death benefit is defined as the higher of the sum assured and the closing unit fund.

Death strain represents the additional amount payable by the insurer over and above the unit fund.

The maturity benefit is equal to the closing unit fund at the end of the policy term.

The maturity benefit is fully funded by the unit fund and therefore does not result in an additional non-unit strain.

| Calculation | Formula |
|--------|--------|
| Death benefit | Max(Sum assured, Closing unit fund) |
| Death strain | Death benefit − Closing unit fund |
| Profit on death | Non-unit cashflow − Death strain |
| Profit on survival | Non-unit cashflow |
| Survival probability | 1 − Mortality probability |
| Closing in-force probability | Opening in-force probability × Survival probability (zero at maturity) |
| Expected profit | Mortality probability × Profit on death + Survival probability × Profit on survival |
| Profit signature | Opening in-force probability × Expected profit |
| Discount factor | 1 / (1 + Discount rate)\^Year |
| Present value of profit | Profit signature × Discount factor |
| PVFP | Sum of discounted annual profit signatures |

The opening in-force probability is initialised to 1 at policy inception. The closing in-force probability in each year becomes the opening in-force probability in the 
subsequent year.

Expected profit represents the probability-weighted profit conditional on the policy being in force at the start of the projection year.

The profit signature allows for the probability of the policy remaining in force from inception to the start of each projection year.

The closing in-force probability is set to zero at maturity to reflect policy termination.

## 4. Model Assumptions

The base model uses the following illustrative assumptions:

| Assumption | Value |
|--------|--------|
| Annual premium | £1,000 |
| Sum assured | £2,000 |
| Premium allocation rate | 90% |
| Bid-offer spread | 5% |
| Mortality charge rate | 1% of sum at risk |
| Unit investment return | 10.5% p.a. |
| Fund management charge rate | 0.5% p.a. |
| Non-unit investment return | 6% p.a. |
| Annual management expenses | £12 |
| **Annual mortality probability** | **1%** |
| **Risk discount rate** | **8% p.a.** |
| Projection period | 5 years |

All assumptions can be modified through the `ModelInputs` dataclass without changing the underlying calculation functions.

The mortality charge rate represents the charge deducted from the policyholder's unit fund, whereas the mortality 
probability represents the assumed probability of death.

Model assumptions are checked against predefined validation rules using the dataclass `__post_init__()` method when the model inputs are initialised.

Assumptions that fail these validation rules raise a `ValueError`.

## 5. Python Implementation

The model is organised into four core functions:

| Function | Description |
|--------|--------|
| `calculate_unit_fund()` | Calculates annual unit fund cashflows and closing fund value |
| `calculate_non_unit_cf()` | Calculates annual non-unit cashflows before benefit strains |
| `calculate_profit()` | Calculates benefits, death strain, expected profit, profit signature and discounted profit |
| `run_projection()` | Coordinates the multi-period projection and returns three structured DataFrames |

The model uses dictionaries to transfer calculated values between functions, avoiding unnecessary recalculation and improving calculation traceability.

The reusable projection engine supports multiple sets of assumptions without modifying the core calculation logic.

### Model Outputs
The base model exports its assumptions and projection results to an Excel workbook containing four worksheets:

- Model Inputs
- Unit Fund
- Non-Unit Cashflow
- Profit Testing

## 6. Model Validation and Automated Testing

The original unit fund and non-unit cashflow calculations were numerically reconciled against a simplified SP2 unit-linked actuarial exercise, with adjustments for the 
excluded expense assumptions.

Version 2 extends the automated regression test coverage to include probability-weighted profit testing, discounted profit projections and model input validation.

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

### Profit Testing Validation

- Profit on survival.
- Probability-weighted expected profit.
- In-force probability roll-forward.
- Annual profit signature.
- Maturity benefit and payment timing.
- Policy termination at maturity.
- Discount factor.
- Present Value of Future Profits.
- Zero mortality scenario.

### Model Input Validation

Parameterised testing is implemented using `pytest.mark.parametrize` to validate invalid assumptions and confirm that the model raises the expected ValueError.

### Test Data Management

Reusable pytest fixtures provide a consistent set of base-case assumptions, keeping numerical regression benchmarks independent of the default model assumptions.

The dataclasses `replace()` function is used to create alternative assumption scenarios without modifying the base-case test inputs.

**Validation result: All 33 automated test cases passed.**

| Test Category | Test Cases |
|---|---:|
| Calculation and regression tests | 10 |
| Profit testing validation | 9 |
| Model input validation | 14 |
| Total | 33 |

| Calculation | Expected result |
|--------|--------|
| Allocated premium | £855.00 |
| Mortality charge | £11.45 |
| Closing unit fund – Year 1 | £927.46 |
| Non-unit cashflow before claims | £158.50 |
| Death strain | £1,072.54 |
| Profit on death | −£914.04 |
| **Profit on survival** | **£158.50** |
| **Expected profit – Year 1** | **£147.77** |
| **Maturity benefit – Year 5** | **£5,711.54** |
| **PVFP – Full projection period** | **£617.39** |

## 7. Sensitivity Analysis

Investment return sensitivity analysis is implemented by running the same calculation engine under five alternative economic scenarios.

| Scenario | Investment Return | Year 5 Closing Unit Fund | PVFP |
|---|---:|---:|---:|
| Stress | −5.0% | £3,610.61 | £596.67 |
| Low | 3.0% | £4,588.42 | £606.68 |
| Moderate | 5.0% | £4,866.94 | £609.41 |
| Base | 10.5% | £5,711.54 | £617.39 |
| High | 15.0% | £6,496.05 | £623.82 |

The sensitivity analysis demonstrates the impact of alternative investment return assumptions on unit fund accumulation, expected profit and the present value of 
future profits.

All other actuarial and economic assumptions remain unchanged across the sensitivity scenarios.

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
|--------|--------|
| `UL_Model_v2.py` | Core actuarial calculation and profit-testing engine |
| `test_UL_Model_v2.py` | Automated calculation, regression and input validation tests |
| `UL_Sensitivity_Analysis_v2.py` | Investment return sensitivity analysis |
| `UL_Model_Results.xlsx` | Model assumptions, cashflow projections and profit-testing results |
| `UL_Sensitivity_Results.xlsx` | Investment return sensitivity results |
| `requirements.txt` | Python library dependencies |
| `README_v2.md` | Model documentation |

## 10. Running the Model

Install the required Python libraries:

`python -m pip install -r requirements.txt`

Run the base actuarial model:

`python UL_Model_v2.py`

Execute automated validation tests:

`python -m pytest test_UL_Model_v2.py -v`

Run investment return sensitivity analysis:

`python UL_Sensitivity_Analysis_v2.py`

## 11. Model Limitations and Future Enhancements

The current version is a simplified actuarial cashflow projection and profit-testing model for a single policy.

The model uses deterministic economic assumptions and probability-weighted mortality decrements.

The following simplifying assumptions and limitations apply:

- Annual rather than monthly cashflow projections.
- Constant mortality probability throughout the policy term.
- No lapse or surrender decrements.
- No initial or acquisition expenses.
- No termination expenses.
- Death benefits are assumed to be payable at the end of the policy year.
- Management expenses are incurred at the end of the year.
- The maturity benefit is fully funded by the unit fund.
- Sufficient unit funds are assumed to be available to meet policy charges.
- Sensitivity analysis is limited to investment returns.
- Single-policy rather than portfolio-level modelling.

Future enhancements may include multiple decrement modelling, age-dependent mortality assumptions, monthly cashflow projections, additional sensitivity scenarios 
and portfolio-level modelling.

## 12. Project Purpose

This project demonstrates the application of Python programming, actuarial modelling, profit testing, model validation and software development principles to life 
insurance cashflow projections.

The Python implementation was developed as a personal actuarial modelling portfolio project and is intended for demonstration and educational purposes.

## 13. Version History

### Version 1

- Annual unit fund and non-unit cashflow projections.
- Death strain and deterministic profit on death.
- Investment return sensitivity analysis.
- 10 automated regression test cases.
- Excel export of model results.

### Version 2

- Probability-weighted actuarial profit testing.
- Death and maturity benefit calculations.
- Mortality and in-force probability projections.
- Expected profit and annual profit signatures.
- Present Value of Future Profits (PVFP).
- Automated model input validation.
- Improved naming conventions for rates and monetary amounts.
- Separation of non-unit cashflows and profit calculations.
- Reusable pytest fixtures and parameterised testing.
- Expanded automated test coverage from 10 to 33 test cases.
- Enhanced investment return sensitivity analysis.
- Prevention of unintended execution when importing modules.