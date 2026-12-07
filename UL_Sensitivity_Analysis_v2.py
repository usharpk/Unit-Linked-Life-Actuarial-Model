from UL_Model_v2 import ModelInputs, run_projection
import pandas as pd

# Define investment return scenarios
scenarios = {
    "Stress": -0.05,
    "Low": 0.03,
    "Moderate": 0.05,
    "Base": 0.105,
    "High": 0.15
}

# Run each scenario
if __name__ == "__main__":
    results = []

    for scenario, inv_return in scenarios.items():

        data = ModelInputs(inv_return_rate=inv_return, no_yrs=5)

        unit_fund_df, _, profit_df = run_projection(data)
        pvfp = profit_df["PV_Profit"].sum()

        results.append({
            "Scenario": scenario,
            "Investment Return": inv_return,
            "Year 1 Unit Fund": unit_fund_df["Unit_Fund_End"].iloc[0],
            "Year 5 Unit Fund": unit_fund_df["Unit_Fund_End"].iloc[-1],
            "Year 1 Expected Profit": profit_df["Expected_Profit"].iloc[0],
            "Year 5 Expected Profit": profit_df["Expected_Profit"].iloc[-1],
            "PVFP" : pvfp
        })

    # Create Sensitivity results DataFrame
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
