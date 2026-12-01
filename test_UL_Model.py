
import pytest

from UL_Model import (
    ModelInputs,
    calculate_unit_fund,
    calculate_non_unit_fund,
    run_projection,
)


# 1. Validate allocated premium
def test_allocated_premium():
    data = ModelInputs()
    result = calculate_unit_fund(data, 1, 0.0)

    assert result["Allocated_Premium"] == pytest.approx(
        855.00, abs=0.005
    )


# 2. Validate mortality charge
def test_mortality_charge():
    data = ModelInputs()
    result = calculate_unit_fund(data, 1, 0.0)

    assert result["Mortality_Charge"] == pytest.approx(
        11.45, abs=0.005
    )


# 3. Validate closing unit fund
def test_closing_unit_fund():
    data = ModelInputs()
    result = calculate_unit_fund(data, 1, 0.0)

    assert result["Unit_Fund_End"] == pytest.approx(
        927.46, abs=0.005
    )


# 4. Validate non-unit cashflow
def test_non_unit_fund():
    data = ModelInputs()
    unit_fund = calculate_unit_fund(data, 1, 0.0)
    result = calculate_non_unit_fund(data, 1, unit_fund)

    assert result["Non_unit_Fund_End"] == pytest.approx(
        158.50, abs=0.005
    )


# 5. Validate profit on death
def test_profit_on_death():
    data = ModelInputs()
    unit_fund = calculate_unit_fund(data, 1, 0.0)
    result = calculate_non_unit_fund(data, 1, unit_fund)

    assert result["Profit_on_Death"] == pytest.approx(
        -914.04, abs=0.005
    )


# 6. Validate five-year projection
def test_five_year_projection():
    data = ModelInputs(no_yrs=5)
    unit_df, non_unit_df = run_projection(data)

    assert len(unit_df) == 5
    assert len(non_unit_df) == 5

    assert unit_df["Unit_Fund_End"].iloc[-1] == pytest.approx(
        5711.54, abs=0.005
    )


# 7. Validate zero fund management charge
def test_zero_fmc():
    data = ModelInputs(fund_mgt_charge=0.0)
    result = calculate_unit_fund(data, 1, 0.0)

    assert result["FMC"] == 0.0


# 8. Validate zero investment return
def test_zero_investment_return():
    data = ModelInputs(inv_return=0.0)
    result = calculate_unit_fund(data, 1, 0.0)

    assert result["Investment_Growth"] == 0.0


# 9. Validate zero sum at risk
def test_zero_sum_at_risk():
    data = ModelInputs()
    unit_fund = calculate_unit_fund(data, 1, 5000.0)
    non_unit_fund = calculate_non_unit_fund(data, 1, unit_fund)

    assert unit_fund["Mortality_Charge"] == 0.0
    assert non_unit_fund["Death_Strain"] == 0.0


# 10. Validate unit fund roll-forward
def test_fund_roll_forward():
    data = ModelInputs(no_yrs=5)
    unit_df, _ = run_projection(data)

    for i in range(1, len(unit_df)):
        assert unit_df["Unit_Fund_Start"].iloc[i] == pytest.approx(
            unit_df["Unit_Fund_End"].iloc[i - 1]
        )