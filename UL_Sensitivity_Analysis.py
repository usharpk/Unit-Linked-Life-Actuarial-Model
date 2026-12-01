from UL_Model import ModelInputs, run_projection
import pandas as pd

# Define investment return scenarios
scenarios = {
    "Stress": -0.05,
    "Low": 0.03,
    "Moderate": 0.05,
    "Base": 0.105,
    "High": 0.15
}

results = []

# Run each scenario
for scenario, inv_return in scenarios.items():

    data = ModelInputs(inv_return=inv_return)

    unit_fund_df, non_unit_fund_df = run_projection(data)

    results.append({
        "Scenario": scenario,
        "Investment Return": inv_return,
        "Year 1 Unit Fund": unit_fund_df["Unit_Fund_End"].iloc[0],
        "Year 5 Unit Fund": unit_fund_df["Unit_Fund_End"].iloc[-1],
        "Year 1 Profit on Death": non_unit_fund_df["Profit_on_Death"].iloc[0],
        "Year 5 Profit on Death": non_unit_fund_df["Profit_on_Death"].iloc[-1]
    })

# Create sensitivity results DataFrame
sensitivity_df = pd.DataFrame(results)

print("\nINVESTMENT RETURN SENSITIVITY ANALYSIS")
print("=" * 100)
print(sensitivity_df.to_string(
    index=False,
    formatters={
        "Investment Return": "{:.1%}".format
    },
    float_format="{:,.2f}".format
))

# Export Sensitivity results to Excel
sensitivity_df.to_excel(
    "UL_Sensitivity_Results.xlsx",
    index=False,
    sheet_name="Sensitivity Analysis"
)

print("\nSensitivity results successfully exported to Excel.")
