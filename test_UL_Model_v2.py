
import pytest
from dataclasses import replace

from UL_Model_v2 import (
    ModelInputs,
    calculate_unit_fund,
    calculate_non_unit_cf,
    calculate_profit,
    run_projection
)

# Create base data
@pytest.fixture
def base_data():
    return ModelInputs(
        premium=1000.00,
        sum_assured=2000.00,
        allocation_rate=0.90,
        bid_offer_spread=0.05,
        mort_charge_rate=0.01,
        inv_return_rate=0.105,
        fund_mgt_charge_rate=0.005,
        non_unit_inv_return_rate=0.06,
        mgt_expense=12.00,
        mort_rate=0.01,
        discount_rate=0.08,
        no_yrs=5
    )

# 1. Validate allocated premium
def test_allocated_premium(base_data):
    
    result = calculate_unit_fund(base_data, 1, 0.0)

    assert result["Allocated_Premium"] == pytest.approx(
        855.00, abs=0.005
    )


# 2. Validate mortality charge
def test_mortality_charge(base_data):
    
    result = calculate_unit_fund(base_data, 1, 0.0)

    assert result["Mortality_Charge"] == pytest.approx(
        11.45, abs=0.005
    )


# 3. Validate closing unit fund
def test_closing_unit_fund(base_data):
 
    result = calculate_unit_fund(base_data, 1, 0.0)

    assert result["Unit_Fund_End"] == pytest.approx(
        927.46, abs=0.005
    )


# 4. Validate non-unit cashflow
def test_non_unit_cf(base_data):
    
    unit_fund = calculate_unit_fund(base_data, 1, 0.0)
    result = calculate_non_unit_cf(base_data, 1, unit_fund)

    assert result["Non_Unit_CF_End"] == pytest.approx(
        158.50, abs=0.005
    )


# 5. Validate profit on death
def test_profit_on_death(base_data):
    
    unit_fund = calculate_unit_fund(base_data, 1, 0.0)
    non_unit_cf = calculate_non_unit_cf(base_data, 1, unit_fund)
    result = calculate_profit(base_data, 1, unit_fund, non_unit_cf, 1.0)

    assert result["Profit_on_Death"] == pytest.approx(
        -914.04, abs=0.005
    )


# 6. Validate five-year projection
def test_five_year_projection(base_data):
    
    unit_df, non_unit_df, profit_df = run_projection(base_data)

    assert len(unit_df) == 5
    assert len(non_unit_df) == 5
    assert len(profit_df) == 5

    assert unit_df["Unit_Fund_End"].iloc[-1] == pytest.approx(
        5711.54, abs=0.005
    )


# 7. Validate zero fund management charge
def test_zero_fmc(base_data):
    data = replace(base_data,fund_mgt_charge_rate = 0.0)
    result = calculate_unit_fund(data, 1, 0.0)

    assert result["FMC"] == 0.0


# 8. Validate zero investment return
def test_zero_investment_return(base_data):
    data = replace(base_data,inv_return_rate = 0.0)
    result = calculate_unit_fund(data, 1, 0.0)

    assert result["Investment_Growth"] == 0.0


# 9. Validate zero sum at risk
def test_zero_sum_at_risk(base_data):
    
    unit_fund = calculate_unit_fund(base_data, 1, 5000.0)
    non_unit_cf = calculate_non_unit_cf(base_data, 1, unit_fund)
    profit = calculate_profit(base_data, 1, unit_fund, non_unit_cf, 1.0)

    assert unit_fund["Mortality_Charge"] == 0.0
    assert profit["Death_Strain"] == 0.0


# 10. Validate unit fund roll-forward
def test_fund_roll_forward(base_data):
   
    unit_df, _, _ = run_projection(base_data)

    for i in range(1, len(unit_df)):
        assert unit_df["Unit_Fund_Start"].iloc[i] == pytest.approx(
            unit_df["Unit_Fund_End"].iloc[i - 1]
        )

# 11. Validate profit on survival
def test_profit_on_survival(base_data):
   
    _, _, profit_df = run_projection(base_data)

    assert profit_df["Profit_on_Survival"].iloc[0] == pytest.approx(
        158.50, abs=0.005
    )

# 12. Validate expected profit
def test_expected_profit(base_data):
    
    _, _, profit_df = run_projection(base_data)

    assert profit_df["Expected_Profit"].iloc[0] == pytest.approx(
        147.77, abs=0.005
    )

# 13. Validate in-force probability roll-forward
def test_inforce_roll_forward(base_data):
    
    _, _, profit_df = run_projection(base_data)

    assert profit_df["Inforce_Start"].iloc[0] == 1.0

    for i in range(1, len(profit_df)):
        assert profit_df["Inforce_Start"].iloc[i] == pytest.approx(
            profit_df["Inforce_End"].iloc[i - 1]
        )

# 14. Validate profit signature
def test_profit_signature(base_data):
  
    _, _, profit_df = run_projection(base_data)

    assert profit_df["Profit_Signature"].iloc[1] == pytest.approx(
        151.88, abs=0.005
    )

# 15. Validate maturity benefit
def test_maturity_benefit(base_data):
    
    unit_df, _, profit_df = run_projection(base_data)

    # No maturity benefit before the final year
    assert (profit_df["Maturity_Benefit"].iloc[:-1] == 0.0).all()

    # Maturity benefit in the final year
    assert profit_df["Maturity_Benefit"].iloc[-1] == pytest.approx(
        5711.54, abs=0.005
    )

    # Maturity benefit equals closing unit fund
    assert profit_df["Maturity_Benefit"].iloc[-1] == pytest.approx(
        unit_df["Unit_Fund_End"].iloc[-1]
    )

# 16. Validate closing in-force probability at maturity
def test_inforce_at_maturity(base_data):
    
    _, _, profit_df = run_projection(base_data)

    assert profit_df["Inforce_End"].iloc[-1] == 0.0

# 17. Validate discount factor
def test_discount_factor(base_data):
    
    _, _, profit_df = run_projection(base_data)

    assert profit_df["Discount_Factor"].iloc[0] == pytest.approx(
        0.925926, abs=0.000001
    )

# 18. Validate present value of future profits
def test_pvfp(base_data):
    
    _, _, profit_df = run_projection(base_data)

    pvfp = profit_df["PV_Profit"].sum()

    assert pvfp == pytest.approx(
        617.39, abs=0.005
    )

# 19. Validate zero mortality assumption
def test_zero_mortality(base_data):
    data = replace(base_data, mort_rate=0.0)
    _, _, profit_df = run_projection(data)

    for i in range(len(profit_df)):
        assert profit_df["Expected_Profit"].iloc[i] == pytest.approx(
            profit_df["Profit_on_Survival"].iloc[i]
        )

# 20. Validate invalid model inputs
@pytest.mark.parametrize(
    "assumption, value",
    [
        ("premium", 0),
        ("premium", -1000),
        ("sum_assured", -2000),
        ("allocation_rate", -0.90),
        ("bid_offer_spread", 1.10),
        ("mort_charge_rate", 1.10),
        ("inv_return_rate", -1.10),
        ("fund_mgt_charge_rate", 1.10),
        ("non_unit_inv_return_rate", -1.10),
        ("mgt_expense", -12),
        ("mort_rate", 1.10),
        ("discount_rate", -1.0),
        ("no_yrs", 0),
        ("no_yrs", 2.5),
    ]
)
def test_invalid_model_inputs(assumption, value):

    with pytest.raises(ValueError):
        ModelInputs(**{assumption: value})