# Regular Premium Unit-Linked Endowment Assurance Cashflow and Profit Testing Model - Version 3

from dataclasses import dataclass
import pandas as pd

# 1. Define and validate model inputs
@dataclass
class ModelInputs:
    """Define policy data and assumptions."""

    # Policy data
    policy_id: str
    age: int
    sex: str
    premium: float
    sum_assured: float
    no_yrs: int

    # Product assumptions
    allocation_rate: float
    bid_offer_spread: float
    mort_charge_rate: float
    fund_mgt_charge_rate: float

    # Economic assumptions
    inv_return_rate: float
    non_unit_inv_return_rate: float
    discount_rate: float

    # Expense assumptions
    initial_expense: float
    renewal_expense: float
    initial_commission_rate: float
    renewal_commission_rate: float

    def __post_init__(self) -> None:
        """Validate model inputs."""
        # Validate policy data
        if not self.policy_id.strip():
            raise ValueError("Policy ID cannot be empty")

        if type(self.age) is not int or self.age < 0:
            raise ValueError("Age must be a non-negative integer")

        if self.sex not in ("M", "F"):
            raise ValueError("Sex must be M or F")

        if self.premium <= 0:
            raise ValueError("Premium must be greater than zero")

        if self.sum_assured < 0:
            raise ValueError("Sum assured cannot be negative")

        if type(self.no_yrs) is not int or self.no_yrs < 1:
            raise ValueError("Projection period must be a positive integer")

        # Validate product assumptions
        if not 0 <= self.allocation_rate <= 1:
            raise ValueError("Allocation rate must be between 0 and 1")

        if not 0 <= self.bid_offer_spread <= 1:
            raise ValueError("Bid-offer spread must be between 0 and 1")

        if not 0 <= self.mort_charge_rate <= 1:
            raise ValueError("Mortality charge rate must be between 0 and 1")

        if not 0 <= self.fund_mgt_charge_rate <= 1:
            raise ValueError("Fund management charge rate must be between 0 and 1")

        # Validate economic assumptions
        if self.inv_return_rate < -1:
            raise ValueError("Investment return cannot be below -100%")
        
        if self.non_unit_inv_return_rate < -1:
            raise ValueError("Non-unit investment return cannot be below -100%")
        
        if self.discount_rate <= -1:
            raise ValueError("Discount rate must be greater than -100%")

        # Validate expense assumptions
        if self.initial_expense < 0:
            raise ValueError("Initial expense cannot be negative")

        if self.renewal_expense < 0:
            raise ValueError("Renewal expense cannot be negative")

        if not 0 <= self.initial_commission_rate <= 1:
            raise ValueError("Initial commission rate must be between 0 and 1")

        if not 0 <= self.renewal_commission_rate <= 1:
            raise ValueError("Renewal commission rate must be between 0 and 1")


# 2. Load input data
def load_data(filename: str) -> pd.DataFrame:
    """Load input data from a CSV file."""
    data_df = pd.read_csv(filename)
    return data_df


# 3. Validate policy data
def validate_policy_data(data_df: pd.DataFrame) -> None:
    """Validate external policy data."""

    # Check for empty dataset
    if data_df.empty:
        raise ValueError("Policy dataset is empty")

    # Check required columns
    required_columns = [
        "policy_id",
        "age",
        "sex",
        "premium",
        "sum_assured",
        "no_yrs"
    ]

    for column in required_columns:
        if column not in data_df.columns:
            raise ValueError(f"Missing policy column: {column}")

    # Check missing values
    if data_df[required_columns].isna().any().any():
        raise ValueError("Policy data contains missing values")

    # Check duplicate policy IDs
    if data_df["policy_id"].duplicated().any():
        raise ValueError("Duplicate policy IDs found")


# 4. Validate mortality assumptions
def validate_mortality_data(mortality_df: pd.DataFrame) -> None:
    """Validate mortality assumptions."""

    # Check for empty mortality table
    if mortality_df.empty:
        raise ValueError("Mortality table is empty")

    # Check required columns and mortality rates
    for column in ["M", "F"]:

        if column not in mortality_df.columns:
            raise ValueError(f"Missing mortality column: {column}")

        if not mortality_df[column].between(0, 1).all():
            raise ValueError(
                f"Invalid mortality rates for {column}"
            )

    # Check duplicate ages
    if mortality_df.index.duplicated().any():
        raise ValueError("Duplicate ages in mortality table")


# 5. Validate surrender assumptions
def validate_surrender_data(surrender_df: pd.DataFrame) -> None:
    """Validate surrender assumptions."""

    # Check required columns and rates
    required_columns = [
        "surrender_rate",
        "surrender_penalty_rate"
    ]

    for column in required_columns:

        if column not in surrender_df.columns:
            raise ValueError(f"Missing surrender column: {column}")

        if not surrender_df[column].between(0, 1).all():
            raise ValueError(f"Invalid rates in {column}")

    # Check duplicate policy years
    if surrender_df.index.duplicated().any():
        raise ValueError("Duplicate years in surrender table")


# 6. Get mortality assumptions
def get_mortality_rate(
    mortality_df: pd.DataFrame,
    age: int,
    sex: str
) -> float:
    """Retrieve mortality rate by age and sex."""
    return mortality_df.loc[age, sex]


# 7. Get surrender assumptions
def get_surrender_rate(
    surrender_df: pd.DataFrame,
    year: int
) -> tuple[float, float]:
    """Retrieve surrender rate and penalty by policy year."""

    surrender_rate = surrender_df.loc[year, "surrender_rate"]
    surrender_penalty_rate = surrender_df.loc[year, "surrender_penalty_rate"]

    return surrender_rate, surrender_penalty_rate


# 8. Calculate unit fund cashflows
def calculate_unit_fund(
    data: ModelInputs,
    year: int,
    prior_fund: float
) -> dict:
    """Calculate annual unit fund cashflows."""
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
        "Unit_Fund_Start": prior_fund,
        "Allocated_Premium": alloc_prem,
        "Mortality_Charge": mort_charge,
        "Investment_Growth": inv_growth,
        "FMC": fund_mgt_charge,
        "Unit_Fund_End": fund_after_charge
    }


# 9. Calculate non-unit cashflows
def calculate_non_unit_cf(
    data: ModelInputs,
    year: int,
    unit_fund_t: dict,
) -> dict:
    """Calculate annual non-unit cashflows."""

    # Expenses and commission
    if year == 1:
        expense = data.initial_expense
        commission = data.premium * data.initial_commission_rate
    else:
        expense = data.renewal_expense
        commission = data.premium * data.renewal_commission_rate

    # Non-unit cashflow at the start
    non_unit_cf_start = (
        data.premium
        - unit_fund_t["Allocated_Premium"]
        + unit_fund_t["Mortality_Charge"]
        - expense
        - commission
    )

    # Investment growth
    non_unit_inv_growth = non_unit_cf_start * data.non_unit_inv_return_rate

    # Non-unit cashflow at the end
    non_unit_cf_end = (
        non_unit_cf_start
        + non_unit_inv_growth
        + unit_fund_t["FMC"]
    )

    return {
        "Year": year,
        "Expenses": expense,
        "Commission": commission,
        "Non_Unit_CF_Start": non_unit_cf_start,
        "Investment_Growth": non_unit_inv_growth,
        "FMC": unit_fund_t["FMC"],
        "Non_Unit_CF_End": non_unit_cf_end,
    }


# 10. Calculate present value of future profits
def calculate_profit(
    data: ModelInputs,
    year: int,
    unit_fund_t: dict,
    non_unit_cf_t: dict,
    inforce_start: float,
    mortality_df: pd.DataFrame,
    surrender_df: pd.DataFrame
) -> dict:
    """Calculate annual expected profit and discounted profit."""

    # Probability of death
    attained_age = data.age + year - 1

    prob_death = get_mortality_rate(mortality_df, attained_age, data.sex)

    # Death benefit
    death_benefit = max(data.sum_assured, unit_fund_t["Unit_Fund_End"])

    # Death strain
    death_strain = death_benefit - unit_fund_t["Unit_Fund_End"]

    # Maturity and surrender benefits
    if year == data.no_yrs:
        maturity_benefit = unit_fund_t["Unit_Fund_End"]

        surrender_rate = 0.0
        surrender_penalty_rate = 0.0
        surrender_penalty = 0.0
        surrender_value = 0.0
        surrender_strain = 0.0
        profit_surrender = 0.0

    else:
        maturity_benefit = 0.0

        surrender_rate, surrender_penalty_rate = get_surrender_rate(surrender_df, year)
        surrender_penalty = unit_fund_t["Unit_Fund_End"] * surrender_penalty_rate
        surrender_value = unit_fund_t["Unit_Fund_End"] - surrender_penalty
        surrender_strain = surrender_value - unit_fund_t["Unit_Fund_End"]
        # Profit on surrender
        profit_surrender = non_unit_cf_t["Non_Unit_CF_End"] - surrender_strain

    # Dependent decrement probabilities
    prob_surrender = (1 - prob_death) * surrender_rate
    prob_survival = 1 - prob_death - prob_surrender

    # Profit on death
    profit_death = non_unit_cf_t["Non_Unit_CF_End"] - death_strain

    # Profit on survival
    profit_survival = non_unit_cf_t["Non_Unit_CF_End"]

    # Expected profit
    exp_profit = (
        profit_death * prob_death
        + profit_survival * prob_survival
        + profit_surrender * prob_surrender
    )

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
        "Age": attained_age,
        "Inforce_Start": inforce_start,
        "Prob_Death": prob_death,
        "Prob_Surrender": prob_surrender,
        "Prob_Survival": prob_survival,
        "Inforce_End": inforce_end,
        "Death_Benefit": death_benefit,
        "Maturity_Benefit": maturity_benefit,
        "Surrender_Value": surrender_value,
        "Death_Strain": death_strain,
        "Surrender_Strain": surrender_strain,
        "Profit_on_Death": profit_death,
        "Profit_on_Survival": profit_survival,
        "Profit_on_Surrender": profit_surrender,
        "Expected_Profit": exp_profit,
        "Profit_Signature": profit_signature,
        "Discount_Factor": discount_factor,
        "PV_Profit": pv_profit
    }


# 11. Run policy projections
def run_projection(
    data_df: pd.DataFrame,
    mortality_df: pd.DataFrame,
    assumptions_df: pd.DataFrame,
    surrender_df: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

    """Project annual unit fund and non-unit cashflows
    and profits for all input policies."""

    # Validate external datasets
    validate_policy_data(data_df)
    validate_mortality_data(mortality_df)
    validate_surrender_data(surrender_df)

    # Check duplicate assumption names
    if assumptions_df["Assumption"].duplicated().any():
        raise ValueError("Duplicate assumption names found")

    # Convert assumptions DataFrame into a dictionary
    assumptions = dict(zip(
        assumptions_df["Assumption"],
        assumptions_df["Value"]
    ))
    uf_results = []
    non_uf_results = []
    profit_results = []

    # Loop through each policy
    for _, policy in data_df.iterrows():

        data = ModelInputs(
            policy_id=policy["policy_id"],
            age=int(policy["age"]),
            sex=policy["sex"],
            premium=float(policy["premium"]),
            sum_assured=float(policy["sum_assured"]),
            no_yrs=int(policy["no_yrs"]),
            **assumptions
        )
        # Initialise values for each policy
        prior_fund = 0.0
        inforce_start = 1.0

        # Loop through projection years
        for year in range(1, data.no_yrs + 1):

            unit_fund_t = calculate_unit_fund(data, year, prior_fund)

            non_unit_cf_t = calculate_non_unit_cf(data, year, unit_fund_t)

            profit_t = calculate_profit(
                data,
                year,
                unit_fund_t,
                non_unit_cf_t,
                inforce_start,
                mortality_df,
                surrender_df
            )

            # Append annual projection results
            uf_results.append({"Policy_ID": data.policy_id, **unit_fund_t})
            non_uf_results.append({"Policy_ID": data.policy_id, **non_unit_cf_t})
            profit_results.append({"Policy_ID": data.policy_id, **profit_t})

            # Roll forward to the next projection year
            prior_fund = unit_fund_t["Unit_Fund_End"]
            inforce_start = profit_t["Inforce_End"]

    return (
        pd.DataFrame(uf_results),
        pd.DataFrame(non_uf_results),
        pd.DataFrame(profit_results)
    )


# 12. Format results
def format_results(worksheet) -> None:
    """Apply Excel number formatting to projection results."""

    integer_columns = [
        "Year",
        "Age"
    ]

    probability_columns = [
        "Inforce_Start",
        "Prob_Death",
        "Prob_Survival",
        "Prob_Surrender",
        "Inforce_End",
        "Discount_Factor"
    ]

    for column in worksheet.iter_cols():

        column_name = column[0].value

        for cell in column[1:]:

            if column_name in integer_columns:
                cell.number_format = "0"

            elif column_name in probability_columns:
                cell.number_format = "0.000000"

            elif isinstance(cell.value, (int, float)):
                cell.number_format = "#,##0.00"


# 13. Run model and export results
if __name__ == "__main__":

    # Load policy data
    data_df = load_data("Policies.csv")

    # Load mortality assumptions
    mortality_df = load_data("Mortality_rates.csv")
    mortality_df = mortality_df.set_index("age")

    # Load product, economic and expense assumptions
    assumptions_df = load_data("Assumptions.csv")

    # Load surrender assumptions
    surrender_df = load_data("Surrender_rates.csv")
    surrender_df = surrender_df.set_index("year")

    unit_fund_df, non_unit_cf_df, profit_df = run_projection(
        data_df,
        mortality_df,
        assumptions_df,
        surrender_df
    )

    # Calculate PVFP for each policy
    summary_df = profit_df.groupby(
        "Policy_ID", as_index=False
    )["PV_Profit"].sum()

    summary_df = summary_df.rename(
        columns={"PV_Profit": "PVFP"}
    )

    # Calculate total portfolio PVFP
    total_df = pd.DataFrame({
        "Policy_ID": ["Total"],
        "PVFP": [summary_df["PVFP"].sum()]
    })

    summary_df = pd.concat(
        [summary_df, total_df],
        ignore_index=True
    )

    # Export results to Excel
    with pd.ExcelWriter(
        "UL_Model_Results.xlsx",
        engine="openpyxl"
    ) as writer:

        summary_df.to_excel(
            writer, sheet_name="Summary", index=False
        )

        data_df.to_excel(
            writer, sheet_name="Data", index=False
        )

        assumptions_df.to_excel(
            writer, sheet_name="Assumptions", index=False
        )

        mortality_df.to_excel(
            writer, sheet_name="Mortality Assumptions", index=True
        )

        surrender_df.to_excel(
            writer, sheet_name="Surrender Assumptions", index=True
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

        # Format Excel results
        for sheet_name in [
            "Summary",
            "Unit Fund",
            "Non-Unit Cashflow",
            "Profit Testing"
        ]:
            format_results(writer.sheets[sheet_name])

    print("\nModel results successfully exported to Excel.")