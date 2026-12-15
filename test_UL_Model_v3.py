
import pytest
import pandas as pd
from dataclasses import replace

from UL_Model_v3 import (
    ModelInputs,
    calculate_unit_fund,
    calculate_non_unit_cf,
    run_projection
)

# Create base data
@pytest.fixture
def base_data():
    return ModelInputs(
        policy_id="POL001",
        age=40,
        sex="F",
        premium=1000.00,
        sum_assured=2000.00,
        no_yrs=5,
        allocation_rate=0.90,
        bid_offer_spread=0.05,
        mort_charge_rate=0.01,
        fund_mgt_charge_rate=0.005,
        inv_return_rate=0.105,
        non_unit_inv_return_rate=0.06,
        discount_rate=0.08,
        initial_expense=100.00,
        renewal_expense=12.00,
        initial_commission_rate=0.10,
        renewal_commission_rate=0.01
    )

@pytest.fixture
def data_df(base_data):
    return pd.DataFrame([{
        "policy_id": base_data.policy_id,
        "age": base_data.age,
        "sex": base_data.sex,
        "premium": base_data.premium,
        "sum_assured": base_data.sum_assured,
        "no_yrs": base_data.no_yrs
    }])

@pytest.fixture
def assumptions_df(base_data):

    assumptions = {
        "allocation_rate": base_data.allocation_rate,
        "bid_offer_spread": base_data.bid_offer_spread,
        "mort_charge_rate": base_data.mort_charge_rate,
        "fund_mgt_charge_rate": base_data.fund_mgt_charge_rate,
        "inv_return_rate": base_data.inv_return_rate,
        "non_unit_inv_return_rate": base_data.non_unit_inv_return_rate,
        "discount_rate": base_data.discount_rate,
        "initial_expense": base_data.initial_expense,
        "renewal_expense": base_data.renewal_expense,
        "initial_commission_rate": base_data.initial_commission_rate,
        "renewal_commission_rate": base_data.renewal_commission_rate
    }

    return pd.DataFrame(
        assumptions.items(),
        columns=["Assumption", "Value"]
    )

@pytest.fixture
def mortality_df():
    return pd.DataFrame({
        "age": [40, 41, 42, 43, 44],
        "M": [0.001731, 0.001871, 0.001970, 0.002115, 0.002275],
        "F": [0.001004, 0.001077, 0.001199, 0.001238, 0.001387]
    }).set_index("age")

@pytest.fixture
def surrender_df():
    return pd.DataFrame({
        "year": [1, 2, 3, 4, 5],
        "surrender_rate": [0.10, 0.09, 0.08, 0.07, 0.06],
        "surrender_penalty_rate": [0.20, 0.175, 0.15, 0.125, 0.10]
    }).set_index("year")

@pytest.fixture
def projection_results(
    data_df,
    mortality_df,
    assumptions_df,
    surrender_df
):
    return run_projection(
        data_df,
        mortality_df,
        assumptions_df,
        surrender_df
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
        -41.50, abs=0.005
    )

# 5. Validate initial expenses and commission
def test_initial_expenses(projection_results):

    _, non_unit_df, _ = projection_results

    assert non_unit_df["Expenses"].iloc[0] == 100.00
    assert non_unit_df["Commission"].iloc[0] == 100.00

# 6. Validate renewal expenses and commission
def test_renewal_expenses(projection_results):

    _, non_unit_df, _ = projection_results

    assert (non_unit_df["Expenses"].iloc[1:] == 12.00).all()
    assert (non_unit_df["Commission"].iloc[1:] == 10.00).all()

 # 7. Validate surrender calculations
def test_surrender_value(projection_results):

    _, _, profit_df = projection_results

    assert profit_df["Surrender_Value"].iloc[0] == pytest.approx(
        741.97, abs=0.005
    )

    assert profit_df["Surrender_Strain"].iloc[0] == pytest.approx(
        -185.49, abs=0.005
    )

    assert profit_df["Profit_on_Surrender"].iloc[0] == pytest.approx(
        143.99, abs=0.005
    )   

# 8. Validate decrement probabilities
def test_decrement_probabilities(projection_results):

    _, _, profit_df = projection_results

    total_probability = (
        profit_df["Prob_Death"]
        + profit_df["Prob_Surrender"]
        + profit_df["Prob_Survival"]
    )

    assert total_probability.tolist() == pytest.approx(
        [1.0] * len(profit_df)
    )

    assert profit_df["Prob_Surrender"].iloc[0] == pytest.approx(
        0.0998996
    )

# 9. Validate maturity calculations
def test_maturity(projection_results):

    unit_df, _, profit_df = projection_results

    # No maturity benefit before final year
    assert (profit_df["Maturity_Benefit"].iloc[:-1] == 0.0).all()

    # Maturity benefit equals closing unit fund
    assert profit_df["Maturity_Benefit"].iloc[-1] == pytest.approx(
        unit_df["Unit_Fund_End"].iloc[-1]
    )

    # No policies remain in force after maturity
    assert profit_df["Inforce_End"].iloc[-1] == 0.0

    # No surrender at maturity
    assert profit_df["Prob_Surrender"].iloc[-1] == 0.0
    assert profit_df["Surrender_Value"].iloc[-1] == 0.0
    assert profit_df["Surrender_Strain"].iloc[-1] == 0.0
    assert profit_df["Profit_on_Surrender"].iloc[-1] == 0.0

# 10. Validate single-policy projection and PVFP
def test_pvfp(projection_results):

    unit_df, non_unit_df, profit_df = projection_results

    assert len(unit_df) == 5
    assert len(non_unit_df) == 5
    assert len(profit_df) == 5

    pvfp = profit_df["PV_Profit"].sum()

    assert pvfp == pytest.approx(
        410.48, abs=0.005
    )

# 11. Validate multiple-policy projection
def test_multiple_policy_projection(
    data_df,
    mortality_df,
    assumptions_df,
    surrender_df
):

    # Create a second identical policy
    second_policy = data_df.copy()
    second_policy["policy_id"] = "POL002"

    # Combine both policies
    portfolio_df = pd.concat(
        [data_df, second_policy],
        ignore_index=True
    )

    # Run portfolio projection
    unit_df, non_unit_df, profit_df = run_projection(
        portfolio_df,
        mortality_df,
        assumptions_df,
        surrender_df
    )

    assert len(unit_df) == 10
    assert len(non_unit_df) == 10
    assert len(profit_df) == 10

    # Calculate PVFP for each policy
    policy_pvfp = profit_df.groupby("Policy_ID")["PV_Profit"].sum()

    assert len(policy_pvfp) == 2
    assert policy_pvfp["POL001"] == pytest.approx(
        410.48, abs=0.005
    )
    assert policy_pvfp["POL002"] == pytest.approx(
        410.48, abs=0.005
    )

# 12. Validate invalid model inputs
@pytest.mark.parametrize(
    "assumption, value",
    [
        ("premium", -1000),
        ("allocation_rate", 1.10),
        ("discount_rate", -1.0),
        ("no_yrs", 0),
        ("initial_expense", -100),
        ("initial_commission_rate", 1.10)
    ]
)
def test_invalid_model_inputs(base_data, assumption, value):

    with pytest.raises(ValueError):
        replace(base_data, **{assumption: value})