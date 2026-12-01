# Regular Premium Unit-Linked product cashflow model

from dataclasses import dataclass, asdict
import pandas as pd

# 1. Define Inputs
@dataclass
class ModelInputs:
    premium: float = 1000.00
    sum_assured: float = 2000.00
    allocation_rate: float = 0.90
    bid_offer_spread: float = 0.05
    mort_charge: float = 0.01
    inv_return: float = 0.105
    fund_mgt_charge: float = 0.005
    non_unit_inv_return: float = 0.06
    mgt_expense: float = 12.00
    no_yrs: int = 5

# 2. Calculate Unit Fund
def calculate_unit_fund(
    data:ModelInputs, 
    year: int, 
    prior_fund: float) -> dict:
    """Calculate annual unit fund cashflows"""
    # Allocated Premium
    alloc_prem = data.premium * data.allocation_rate * (1 - data.bid_offer_spread)

    # Sum at risk and Mortality Charge
    sum_at_risk = max(0, data.sum_assured - prior_fund - alloc_prem)
    mort_charge = sum_at_risk * data.mort_charge
  
    # Fund After Mortality Charge
    fund_after_mort_charge = prior_fund + alloc_prem - mort_charge
    
    # Investment Growth
    inv_growth = fund_after_mort_charge * data.inv_return
 
    # Fund Before FMC
    fund_bef_charge = fund_after_mort_charge + inv_growth
    
    # Fund Management Charge
    fund_mgt_charge = fund_bef_charge * data.fund_mgt_charge
    
    # Fund After Charges
    fund_after_charge = fund_bef_charge - fund_mgt_charge

    return {
        "Year": year,
        'Unit_Fund_Start': prior_fund,
        'Allocated_Premium': alloc_prem,
        'Mortality_Charge': mort_charge,
        'Investment_Growth': inv_growth,
        'FMC': fund_mgt_charge,
        'Unit_Fund_End': fund_after_charge
    }
    
# 3. Calculate Non-Unit Cashflows
def calculate_non_unit_fund(
    data:ModelInputs, 
    year: int, 
    unit_fund_t: dict) -> dict:
    
    """Calculate annual non-unit fund cashflows"""
    # Non-unit cashflow at the start
    non_unit_fund_start = data.premium - unit_fund_t["Allocated_Premium"] + unit_fund_t["Mortality_Charge"]

    # Investment growth
    non_unit_inv_growth = non_unit_fund_start * data.non_unit_inv_return

    # Death strain
    death_strain = max(0, data.sum_assured - unit_fund_t["Unit_Fund_End"]) 

    # Non-unit cashflow at the end
    non_unit_fund_end = non_unit_fund_start + non_unit_inv_growth + unit_fund_t["FMC"] - data.mgt_expense 

    # Profit on death
    profit_death = non_unit_fund_end - death_strain

    return {
            "Year": year,
            "Non_unit_Fund_Start": non_unit_fund_start,
            "Investment_Growth": non_unit_inv_growth,
            "FMC": unit_fund_t["FMC"],
            "Expenses": data.mgt_expense,
            "Non_unit_Fund_End": non_unit_fund_end,
            "Death_Strain": death_strain,
            "Profit_on_Death": profit_death
        }

    
# 4. Run Projection
def run_projection(
    data:ModelInputs
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Project unit and non-unit cashflows"""
    prior_fund = 0
    uf_results = []
    non_uf_results = []

    for year in range (1, data.no_yrs + 1):

        unit_fund_t = calculate_unit_fund(data, year, prior_fund)

        non_unit_fund_t = calculate_non_unit_fund(data, year, unit_fund_t)
        
        uf_results.append(unit_fund_t)
        non_uf_results.append(non_unit_fund_t)
    
        prior_fund = unit_fund_t["Unit_Fund_End"]

    return (pd.DataFrame(uf_results), pd.DataFrame(non_uf_results))



# 5. Run model and Get results
if __name__ == "__main__":
    model_data = ModelInputs()

    unit_fund_df, non_unit_fund_df = run_projection(model_data)

    print("\nUNIT FUND PROJECTION")
    print("=" * 100)
    print(unit_fund_df.round(2).to_string(index=False))

    print("\nNON-UNIT CASHFLOW PROJECTION")
    print("=" * 100)
    print(non_unit_fund_df.round(2).to_string(index=False))

    # Convert model inputs into a DataFrame
    inputs_df = pd.DataFrame(
        asdict(model_data).items(),
        columns=["Assumption", "Value"]
    )

    # Export results to Excel
    with pd.ExcelWriter(
        "UL_Model_Results.xlsx",
        engine="openpyxl"
    ) as writer:

        inputs_df.to_excel(
            writer, sheet_name="Model Inputs", index=False
        )

        unit_fund_df.to_excel(
            writer, sheet_name="Unit Fund", index=False
        )

        non_unit_fund_df.to_excel(
            writer, sheet_name="Non-Unit Fund", index=False
        )

    print("\nModel results successfully exported to Excel.")