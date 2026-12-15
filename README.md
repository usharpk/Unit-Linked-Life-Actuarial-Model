# Regular Premium Unit-Linked Actuarial Cashflow and Profit Testing Model — Version 3

## 1. Project Overview

A Python-based actuarial cashflow projection and profit-testing model for a regular premium unit-linked endowment assurance product.

The model projects unit fund values, non-unit cashflows, policy charges, death, surrender and maturity benefits, probability-weighted expected profits, profit signatures and the present value of future profits (PVFP) for individual policies and portfolios.

Version 3 extends the calculation engine to support external policy data and actuarial assumptions, multiple-policy projections, age- and sex-dependent mortality, duration-dependent surrender rates and penalties, and initial and renewal expenses and commissions.

The calculation engine uses a modular, function-based approach, with structured model inputs, lightweight input validation, reusable calculation functions, automated regression testing and portfolio-level investment return sensitivity analysis.

## 2. Model Features

- Configurable policy data and actuarial assumptions using Python dataclasses and external CSV files.
- Single-policy and multiple-policy projections using a common calculation engine.
- Multi-period unit fund and non-unit cashflow projections.
- Premium allocation, bid-offer spread, sum at risk and mortality charge calculations.
- Unit and non-unit investment growth and fund management charges.
- Initial and renewal expenses and commissions.
- Age- and sex-dependent mortality assumptions.
- Duration-dependent surrender rates and penalties.
- Death, surrender and maturity benefit calculations.
- Death and surrender strain calculations.
- Multiple-decrement modelling incorporating mortality, surrender and survival.
- In-force probability projections and profit on death, surrender and survival.
- Probability-weighted expected profits and annual profit signatures.
- Policy-level and portfolio-level PVFP.
- Individual model input and external dataset validation.
- Portfolio-level investment return sensitivity analysis.
- Automated numerical regression and input validation tests using pytest.
- Reusable pytest fixtures, fixture dependencies and parameterised testing.
- Structured model inputs and outputs using Pandas DataFrames.
- Excel export of policy data, assumption tables and projection results, with reusable number formatting.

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

The non-unit cashflows incorporate premium less the cost of allocation, mortality charge income, expenses, commissions, non-unit investment growth and fund management charge income.

Initial expenses and commission apply in the first policy year only. Renewal expenses and commission apply from the second policy year onwards. Expenses and commissions are deducted at the beginning of each policy year before calculating non-unit investment growth. Renewal expenses remain fixed in nominal terms throughout the policy term.

| Calculation | Formula |
|---|---|
| Initial commission | Annual premium × Initial commission rate |
| Renewal commission | Annual premium × Renewal commission rate |
| Opening non-unit cashflow | Premium − Allocated premium + Mortality charge − Expenses − Commission |
| Non-unit investment growth | Opening non-unit cashflow × Non-unit investment return |
| Closing non-unit cashflow | Opening non-unit cashflow + Non-unit investment growth + Fund management charge |

A negative opening non-unit cashflow generates negative investment growth under a positive non-unit investment return assumption, representing the assumed financing cost of the cashflow deficit.

### Profit Testing

Profit testing is performed annually, allowing for mortality, surrender and survival probabilities and the opening in-force probability.

The death benefit is defined as the higher of the sum assured and the closing unit fund. Death strain represents the additional amount payable by the insurer over and above the unit fund.

The maturity benefit is equal to the closing unit fund at the end of the policy term. It is fully funded by the unit fund and therefore does not result in an additional non-unit strain.

On early surrender, the bid value of the unit fund less a duration-dependent surrender penalty is payable at the end of the policy year. Surrender strain represents the difference between the surrender value and the closing unit fund. A negative surrender strain represents a gain to the insurer.

Surrender is assumed to occur conditional on survival from death. No surrender is permitted in the maturity year; the applied surrender rate, penalty rate, surrender value, surrender strain and profit on surrender are set to zero in that year.

| Calculation | Formula |
|---|---|
| Attained age | Entry age + Policy year − 1 |
| Death benefit | Max(Sum assured, Closing unit fund) |
| Death strain | Death benefit − Closing unit fund |
| Surrender penalty (before maturity) | Closing unit fund × Surrender penalty rate |
| Surrender value (before maturity) | Closing unit fund − Surrender penalty |
| Surrender strain (before maturity) | Surrender value − Closing unit fund |
| Profit on death | Closing non-unit cashflow − Death strain |
| Profit on surrender (before maturity) | Closing non-unit cashflow − Surrender strain |
| Profit on survival | Closing non-unit cashflow |
| Death probability | Mortality rate at attained age, by sex |
| Dependent surrender probability | (1 − Death probability) × Surrender rate |
| Survival probability | 1 − Death probability − Dependent surrender probability |
| Closing in-force probability | Opening in-force probability × Survival probability (zero at maturity) |
| Expected profit | Death probability × Profit on death + Surrender probability × Profit on surrender + Survival probability × Profit on survival |
| Profit signature | Opening in-force probability × Expected profit |
| Discount factor | 1 / (1 + Discount rate)^Year |
| Present value of profit | Profit signature × Discount factor |
| Policy PVFP | Sum of discounted annual profits for each policy |
| Portfolio PVFP | Sum of individual policy PVFP |

The opening in-force probability is initialised to 1 at policy inception. The closing in-force probability in each year becomes the opening in-force probability in the subsequent year.

Expected profit represents probability-weighted profit conditional on the policy being in force at the start of the projection year. The profit signature allows for the probability of the policy remaining in force from inception to the start of each projection year.

In the maturity year, survival means survival to maturity, rather than continuation into another policy year. Closing in-force probability is therefore set to zero.

## 4. Model Assumptions

The model uses externally supplied policy data and actuarial assumptions. The following illustrative common assumptions are used in the base-case projection.

| Assumption | Value |
|---|---:|
| Premium allocation rate | 90% |
| Bid-offer spread | 5% |
| Mortality charge rate | 1% of sum at risk |
| Unit investment return | 10.5% p.a. |
| Fund management charge rate | 0.5% p.a. |
| Non-unit investment return | 6% p.a. |
| Initial expense | £100 |
| Renewal expense | £12 p.a. |
| Initial commission rate | 10% of premium |
| Renewal commission rate | 1% of premium |
| Mortality probability | Age- and sex-dependent |
| Surrender rate | Duration-dependent |
| Surrender penalty rate | Duration-dependent |
| Risk discount rate | 8% p.a. |

### External Input Files

| Input file | Description | Required columns |
|---|---|---|
| `Policies.csv` | Individual policy data | `policy_id`, `age`, `sex`, `premium`, `sum_assured`, `no_yrs` |
| `Assumptions.csv` | Common product, economic and expense assumptions | `Assumption`, `Value` |
| `Mortality_rates.csv` | Annual mortality rates by attained age and sex | `age`, `M`, `F` |
| `Surrender_rates.csv` | Surrender rates and penalties by policy duration | `year`, `surrender_rate`, `surrender_penalty_rate` |

Policy data and actuarial assumptions can be modified through these CSV files without changing the underlying calculation functions. Rates are expressed as decimals (for example, 10.5% is entered as `0.105`). Mortality and surrender tables use age and policy year as lookup indexes respectively.

The mortality charge rate represents the charge deducted from the policyholder's unit fund, whereas the mortality probability represents the assumed probability of death.

Individual policy inputs and common assumptions are checked using the dataclass `__post_init__()` method. External dataset checks cover required policy columns, missing policy values, duplicate policy IDs, required mortality and surrender rate columns, valid rate ranges and duplicate lookup indexes. Duplicate common assumption names are checked before dictionary conversion.

## 5. Python Implementation

The model is organised into reusable calculation and supporting functions.

| Class or function | Description |
|---|---|
| `ModelInputs` | Dataclass containing individual policy data and common assumptions |
| `__post_init__()` | Validates individual model inputs |
| `load_data()` | Loads external CSV files |
| `validate_policy_data()` | Performs basic policy dataset validation |
| `validate_mortality_data()` | Validates mortality table integrity |
| `validate_surrender_data()` | Validates surrender table integrity |
| `get_mortality_rate()` | Retrieves mortality rates by attained age and sex |
| `get_surrender_rate()` | Retrieves surrender and penalty rates by policy duration |
| `calculate_unit_fund()` | Calculates annual unit fund cashflows |
| `calculate_non_unit_cf()` | Calculates annual non-unit cashflows, expenses and commissions |
| `calculate_profit()` | Calculates benefits, strains, expected profit, profit signature and discounted profit |
| `run_projection()` | Validates datasets, coordinates multiple-policy projections and returns three DataFrames |
| `format_results()` | Applies reusable Excel number formatting |

The projection engine uses nested loops to project each policy over its individual policy term. The opening unit fund and in-force probability are initialised independently for each policy.

Dictionaries transfer calculated values between functions, avoiding unnecessary recalculation and improving calculation traceability. Pandas DataFrames manage external inputs and consolidate results. Dictionary unpacking is used to initialise policy-level model inputs from common assumptions.

The reusable projection engine supports multiple sets of assumptions without modifying the core calculation logic. The main execution block is protected by `if __name__ == "__main__":` so that calculation functions can be imported by the sensitivity and test scripts without automatically running the main model.

### Model Outputs

The model exports eight worksheets to `UL_Model_Results.xlsx`:

| Worksheet | Description |
|---|---|
| Summary | Individual policy and total portfolio PVFP |
| Data | Policy data used in the projection |
| Assumptions | Common actuarial assumptions |
| Mortality Assumptions | Mortality assumption table, including age |
| Surrender Assumptions | Surrender and penalty assumptions, including policy year |
| Unit Fund | Annual unit fund projections |
| Non-Unit Cashflow | Annual non-unit cashflow projections |
| Profit Testing | Annual profit-testing results |

## 6. Model Validation and Automated Testing

The original unit fund and non-unit cashflow calculations were numerically reconciled against a simplified SP2 unit-linked actuarial exercise, with adjustments for the excluded expense assumptions.

Version 3 has been numerically validated using single-policy and multiple-policy projections. Automated testing using pytest verifies core cashflow calculations, expenses and commissions, surrender calculations, decrement probabilities, maturity, PVFP regression and model input validation.

### Automated Test Coverage

| Test | Description |
|---|---|
| Allocated premium | Premium allocation calculation |
| Mortality charge | Mortality charge calculation |
| Closing unit fund | Annual closing fund value |
| Non-unit cashflow | Non-unit cashflow calculation |
| Initial expenses | Initial expense and commission |
| Renewal expenses | Renewal expense and commission |
| Surrender value | Surrender value, strain and profit |
| Decrement probabilities | Mortality, surrender and survival probabilities |
| Maturity | Maturity benefit, termination and absence of surrender |
| Single-policy PVFP | Five-year projection and numerical regression |
| Multiple-policy projection | Independent projections for two identical policies with distinct IDs |
| Invalid model inputs | Parameterised exception testing |

### Test Data Management

Reusable pytest fixtures provide controlled policy data, common assumptions, mortality and surrender DataFrames. Fixture dependencies allow the same projection setup to be used across test functions.

Fixed test inputs ensure that numerical regression tests remain independent of changes to the external CSV files. The dataclasses `replace()` function, `pytest.mark.parametrize` and `pytest.raises()` are used to test invalid model inputs. Floating-point results are compared using `pytest.approx()`.

### Test Results

**Validation result: All 17 automated test cases passed.**

| Test category | Test cases |
|---|---:|
| Unit fund and non-unit cashflow calculations | 4 |
| Expense and commission calculations | 2 |
| Surrender and decrement calculations | 2 |
| Maturity calculations | 1 |
| Single-policy and multiple-policy regression | 2 |
| Parameterised input validation | 6 |
| **Total** | **17** |

### Numerical Validation

The single-policy example uses a female policyholder aged 40, with an annual premium of £1,000, a sum assured of £2,000 and a five-year policy term.

| Calculation | Expected result |
|---|---:|
| Allocated premium — Year 1 | £855.00 |
| Mortality charge — Year 1 | £11.45 |
| Closing unit fund — Year 1 | £927.46 |
| Closing non-unit cashflow — Year 1 | −£41.50 |
| Surrender value — Year 1 | £741.97 |
| Surrender strain — Year 1 | −£185.49 |
| Profit on surrender — Year 1 | £143.99 |
| Expected profit — Year 1 | −£24.05 |
| Maturity benefit — Year 5 | £5,711.54 |
| **Single-policy PVFP** | **£410.48** |

The sample portfolio contains 50 policies with 552 annual projection records. Its total PVFP is **£65,263.72**. The single-policy benchmark is reproduced for POL001 within the portfolio projection.

The 50-policy reconciliation is a separate numerical validation exercise, rather than an additional case in the 17-case automated test suite.

## 7. Sensitivity Analysis

Portfolio-level investment return sensitivity analysis is implemented by running the same calculation engine under five alternative economic scenarios.

For each scenario, a copy of the common assumptions DataFrame is created and the unit investment return assumption is modified using Pandas conditional row selection (`.loc[]`). All other policy data and actuarial assumptions remain unchanged.

| Scenario | Investment return | Portfolio PVFP |
|---|---:|---:|
| Stress | −5.0% | £56,894.25 |
| Low | 3.0% | £60,215.40 |
| Moderate | 5.0% | £61,337.94 |
| Base | 10.5% | £65,263.72 |
| High | 15.0% | £69,738.98 |

These results use the illustrative 50-policy portfolio and the base assumptions specified above. The base scenario reconciles to the main model PVFP. Higher unit investment returns generally increase fund management charge income and can reduce death strain under this model's assumptions.

Results are exported to `UL_Sensitivity_Results.xlsx`. The base scenario investment return is specified in the scenario dictionary and should be kept consistent with `Assumptions.csv` if the base assumption changes.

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
| `UL_Model_v3.py` | Core actuarial calculation and portfolio projection engine |
| `test_UL_Model_v3.py` | Automated calculation, regression and input validation tests |
| `UL_Sensitivity_Analysis_v3.py` | Portfolio investment return sensitivity analysis |
| `Policies.csv` | External policy data |
| `Assumptions.csv` | Common actuarial assumptions |
| `Mortality_rates.csv` | Age- and sex-dependent mortality assumptions |
| `Surrender_rates.csv` | Duration-dependent surrender and penalty assumptions |
| `UL_Model_Results.xlsx` | Policy data, assumptions and projection results (generated output) |
| `UL_Sensitivity_Results.xlsx` | Portfolio sensitivity results (generated output) |
| `requirements.txt` | Python library dependencies |
| `README_v3.md` | Version 3 model documentation |

## 10. Running the Model

Navigate to the Version 3 directory and ensure all four input CSV files are available in the working directory.

Install the required Python libraries:

```bash
python -m pip install -r requirements.txt
```

Run the base actuarial model:

```bash
python UL_Model_v3.py
```

Execute automated tests:

```bash
python -m pytest test_UL_Model_v3.py -v
```

Run investment return sensitivity analysis:

```bash
python UL_Sensitivity_Analysis_v3.py
```

The main model and sensitivity scripts generate separate Excel workbooks. Close any existing output workbook in Excel before rerunning the corresponding script.

## 11. Model Limitations and Future Enhancements

The current version is a simplified actuarial cashflow projection and profit-testing model supporting individual policies and portfolios of regular premium unit-linked endowment assurance policies. It uses deterministic economic assumptions and probability-weighted mortality and surrender decrements.

The following simplifying assumptions and limitations apply:

- New business projections from policy inception, with a zero opening unit fund.
- Annual rather than monthly cashflow projections.
- Entry age and policy term are supplied as whole years. Fractional inputs are outside the model scope; integer conversion does not independently validate fractional values.
- Annual premium payments at the beginning of each policy year.
- Mortality and surrender decrements occur at the end of each policy year.
- Surrender is conditional on survival from death, and no surrender is permitted in the maturity year.
- Expenses and commissions are incurred at the beginning of each policy year.
- Renewal expenses are fixed in nominal terms, with no expense inflation.
- No claim or termination expenses.
- The maturity benefit is fully funded by the unit fund.
- Sufficient unit funds are assumed to be available to meet policy charges.
- No allowance for non-unit reserves, tax or regulatory capital.
- Policy data and assumptions are assumed to have been validated upstream. Model-level validation is limited to basic input integrity and calculation compatibility; missing assumption coverage is detected during lookup.
- Policy records are projected individually without model point weights.
- Sensitivity analysis is limited to investment returns.
- Output workbooks provide calculation traceability but are overwritten on subsequent runs; a historical run audit trail is not implemented.

Future enhancements may include in-force business modelling, valuation dates and remaining policy terms, monthly cashflow projections, model point weights, expense inflation, additional actuarial sensitivities, run information and audit trail, and non-unit reserve calculations.

The assumptions are illustrative and are not calibrated to an insurer's actual experience or intended for regulatory valuation or commercial pricing decisions.

## 12. Project Purpose

This project demonstrates the application of Python programming, actuarial modelling, profit testing, model validation and software development principles to life insurance cashflow projections.

The Python implementation was developed as a personal actuarial modelling portfolio project and is intended for demonstration and educational purposes.

Version 3 demonstrates the progression from a single-policy calculation model to a reusable portfolio projection engine incorporating external data management, actuarial assumption tables, multiple-decrement modelling, automated testing and model validation controls.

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

### Version 3

- External policy data and actuarial assumptions using CSV files.
- Consolidated single-policy and multiple-policy projection engine.
- Age- and sex-dependent mortality assumptions.
- Duration-dependent surrender rates and penalties.
- Multiple-decrement modelling incorporating mortality and surrender.
- Surrender value, surrender strain and profit on surrender.
- Initial and renewal expenses and commissions.
- Policy-level and portfolio-level PVFP.
- Lightweight external dataset validation and duplicate common assumption checks.
- Portfolio-level investment return sensitivity analysis.
- Reusable DataFrame fixtures and fixture dependencies.
- Revised and streamlined automated test suite comprising 17 test cases.
- Numerical reconciliation of single-policy and 50-policy projections.
- Enhanced Excel reporting and assumption traceability.
- Improved code formatting and organisation.
