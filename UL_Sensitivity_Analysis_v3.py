from UL_Model_v3 import load_data, run_projection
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

    results = []

    for scenario, inv_return in scenarios.items():

        # Create copy of base assumptions
        scenario_assumptions_df = assumptions_df.copy()

        # Update investment return assumption
        scenario_assumptions_df.loc[
            scenario_assumptions_df["Assumption"] == "inv_return_rate",
            "Value"
        ] = inv_return

        # Run portfolio projection
        _, _, profit_df = run_projection(
            data_df,
            mortality_df,
            scenario_assumptions_df,
            surrender_df
        )

        # Calculate PVFP
        pvfp = profit_df["PV_Profit"].sum()

        results.append({
            "Scenario": scenario,
            "Investment Return": inv_return,
            "PVFP" : pvfp
        })

    # Create sensitivity results DataFrame
    sensitivity_df = pd.DataFrame(results)

    # Export Sensitivity results to Excel
    with pd.ExcelWriter(
            "UL_Sensitivity_Results.xlsx",
            engine="openpyxl"
        ) as writer:
    
            sensitivity_df.to_excel(
                writer, 
                index=False,
                sheet_name="Sensitivity Analysis"
            )

            worksheet = writer.sheets["Sensitivity Analysis"]

            # Format investment return
            for cell in worksheet["B"][1:]:
                cell.number_format = "0.00%"

            # Format PVFP
            for cell in worksheet["C"][1:]:
                cell.number_format = "£#,##0.00"

    print("\nSensitivity results successfully exported to Excel.")
