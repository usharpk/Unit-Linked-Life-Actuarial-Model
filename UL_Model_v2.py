# Regular Premium Unit-Linked Endowment Assurance Cashflow and Profit Testing Model - Version 2

from dataclasses import dataclass, asdict
import pandas as pd

# 1. Define Inputs
@dataclass
class ModelInputs:
    premium: float = 1000.00
    sum_assured: float = 2000.00
    allocation_rate: float = 0.90
    bid_offer_spread: float = 0.05
    mort_charge_rate: float = 0.01
    inv_return_rate: float = 0.105
    fund_mgt_charge_rate: float = 0.005
    non_unit_inv_return_rate: float = 0.06
    mgt_expense: float = 12.00
    mort_rate: float = 0.01
    discount_rate: float = 0.08
    no_yrs: int = 5

    def __post_init__(self):
        """Validate model input assumptions."""

        if self.premium <= 0:
            raise ValueError("Premium must be greater than zero")

        if self.sum_assured < 0:
            raise ValueError("Sum assured cannot be negative")

        if self.allocation_rate < 0:
            raise ValueError("Allocation rate cannot be negative")

        if not 0 <= self.bid_offer_spread <= 1:
            raise ValueError("Bid-offer spread must be between 0 and 1")

        if not 0 <= self.mort_charge_rate <= 1:
            raise ValueError("Mortality charge rate must be between 0 and 1")

        if self.inv_return_rate < -1:
            raise ValueError("Investment return cannot be below -100%")

        if not 0 <= self.fund_mgt_charge_rate <= 1:
            raise ValueError("Fund management charge rate must be between 0 and 1")

        if self.non_unit_inv_return_rate < -1:
            raise ValueError("Non-unit investment return cannot be below -100%")

        if self.mgt_expense < 0:
            raise ValueError("Management expense cannot be negative")

        if not 0 <= self.mort_rate <= 1:
            raise ValueError("Mortality rate must be between 0 and 1")

        if self.discount_rate <= -1:
            raise ValueError("Discount rate must be greater than -100%")

        if type(self.no_yrs) is not int or self.no_yrs < 1:
            raise ValueError("Projection period must be a positive integer")

# 2. Calculate Unit Fund
def calculate_unit_fund(
    data: ModelInputs, 
    year: int, 
    prior_fund: float) -> dict:
    """Calculate annual unit fund cashflows"""
    # Allocated Premium
    alloc_prem = data.premium * data.allocation_rate * (1 - data.bid_offer_spread)

    # Sum at risk and Mortality Charge
    sum_at_risk = max(0, data.sum_assured - prior_fund - alloc_prem)
    mort_charge = sum_at_risk * data.mort_charge_rate
  
    # Fund After Mortality Charge
    fund_after_mort_charge = prior_fund + alloc_prem - mort_charge
    
    # Investment Growth
    inv_growth = fund_after_mort_charge * data.inv_return_rate
 
    # Fund Before FMC
    fund_bef_charge = fund_after_mort_charge + inv_growth
    
    # Fund Management Charge
    fund_mgt_charge = fund_bef_charge * data.fund_mgt_charge_rate
    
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
def calculate_non_unit_cf(
    data: ModelInputs, 
    year: int, 
    unit_fund_t: dict) -> dict:
    """Calculate annual non-unit cashflows"""
    # Non-unit cashflow at the start
    non_unit_cf_start = data.premium - unit_fund_t["Allocated_Premium"] + unit_fund_t["Mortality_Charge"]

    # Investment growth
    non_unit_inv_growth = non_unit_cf_start * data.non_unit_inv_return_rate

    # Non-unit cashflow at the end
    non_unit_cf_end = non_unit_cf_start + non_unit_inv_growth + unit_fund_t["FMC"] - data.mgt_expense 

    return {
            "Year": year,
            "Non_Unit_CF_Start": non_unit_cf_start,
            "Investment_Growth": non_unit_inv_growth,
            "FMC": unit_fund_t["FMC"],
            "Expenses": data.mgt_expense,
            "Non_Unit_CF_End": non_unit_cf_end,
        }

# 4. Calculate PV of Future Profits
def calculate_profit(
    data: ModelInputs, 
    year: int, 
    unit_fund_t: dict,
    non_unit_cf_t: dict,
    inforce_start: float) -> dict:
    """Calculates annual expected profit"""    

    # Probability of death and survival
    prob_death = data.mort_rate
    prob_survival = 1 - prob_death

    # Death benefit
    death_benefit = max(data.sum_assured, unit_fund_t["Unit_Fund_End"]) 
    
    # Death strain
    death_strain = death_benefit - unit_fund_t["Unit_Fund_End"]

    # Maturity benefit
    if year == data.no_yrs:
        maturity_benefit = unit_fund_t["Unit_Fund_End"]
    else:
        maturity_benefit = 0.0

    # Profit on death
    profit_death = non_unit_cf_t["Non_Unit_CF_End"] - death_strain

    # Profit on survival
    profit_survival = non_unit_cf_t["Non_Unit_CF_End"]

    # Expected profit margin
    exp_profit = (profit_death * prob_death + profit_survival * prob_survival)

    # Profit signature
    profit_signature = exp_profit * inforce_start

    # Closing in-force probability
    if year == data.no_yrs:
        inforce_end = 0.0
    else:
        inforce_end = inforce_start * prob_survival

    # Discount factor
    discount_factor = 1 / (1 + data.discount_rate) ** year

    # PV profit
    pv_profit = profit_signature * discount_factor
    
    return {
                "Year": year,
                "Inforce_Start": inforce_start,
                "Prob_Death": prob_death,
                "Prob_Survival": prob_survival,
                "Inforce_End": inforce_end,
                "Death_Benefit": death_benefit,
                "Maturity_Benefit": maturity_benefit,
                "Death_Strain": death_strain,
                "Profit_on_Death": profit_death,
                "Profit_on_Survival": profit_survival,
                "Expected_Profit": exp_profit,
                "Profit_Signature": profit_signature,
                "Discount_Factor": discount_factor,
                "PV_Profit": pv_profit
            }

# 5. Run Projection
def run_projection(
    data: ModelInputs
    ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Project unit and non-unit cashflows"""
    prior_fund = 0.0
    inforce_start = 1.0

    uf_results = []
    non_uf_results = []
    profit_results = []

    for year in range (1, data.no_yrs + 1):

        unit_fund_t = calculate_unit_fund(data, year, prior_fund)

        non_unit_cf_t = calculate_non_unit_cf(data, year, unit_fund_t)

        profit_t = calculate_profit(data, year, unit_fund_t, non_unit_cf_t, inforce_start)
        
        uf_results.append(unit_fund_t)
        non_uf_results.append(non_unit_cf_t)
        profit_results.append(profit_t)
    
        prior_fund = unit_fund_t["Unit_Fund_End"]
        inforce_start = profit_t["Inforce_End"]

    return (pd.DataFrame(uf_results), pd.DataFrame(non_uf_results), pd.DataFrame(profit_results))


# 5. Run model and Get results
if __name__ == "__main__":
    data = ModelInputs()

    unit_fund_df, non_unit_cf_df, profit_df = run_projection(data)

    print("\nUNIT FUND PROJECTION")
    print("=" * 100)
    print(unit_fund_df.round(2).to_string(index=False))

    print("\nNON-UNIT CASHFLOW PROJECTION")
    print("=" * 100)
    print(non_unit_cf_df.round(2).to_string(index=False))

    print("\nPROFIT TESTING")
    print("=" * 100)
    print(profit_df.round(4).to_string(index=False))

    # Calculate Present value of Future Profits
    pvfp = profit_df["PV_Profit"].sum()
    print(f"\nPresent Value of Future Profits: £{pvfp:,.2f}") 

    # Convert model inputs into a DataFrame
    inputs_df = pd.DataFrame(
        asdict(data).items(),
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

        non_unit_cf_df.to_excel(
            writer, sheet_name="Non-Unit Cashflow", index=False
        )

        profit_df.to_excel(
                    writer, sheet_name="Profit Testing", index=False
                )

    print("\nModel results successfully exported to Excel.")