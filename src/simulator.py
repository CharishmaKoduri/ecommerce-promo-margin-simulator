
import pandas as pd

from config import ROOT_DIR, OUTPUT_DIR


def load_data():

    file_path = (
        ROOT_DIR / "data" / "processed" / "fact_orders.csv"
    )

    df = pd.read_csv(file_path)

    df["order_date"] = pd.to_datetime(
        df["order_date"]
    )

    return df


def run_simulation(df):

    # ---------------------------------------
    # STEP 1: Calculate category margins
    # ---------------------------------------

    category_metrics = (
        df.groupby("category")
        .agg(
            category_revenue=("revenue", "sum"),
            category_profit=("net_margin", "sum")
        )
    )

    category_metrics["category_margin_pct"] = (
        category_metrics["category_profit"]
        / category_metrics["category_revenue"]
    )

    df = df.copy()

    df["category_margin_pct"] = (
        df["category"]
        .map(category_metrics["category_margin_pct"])
    )

    # ---------------------------------------
    # STEP 2: Define promotional scenarios
    # ---------------------------------------

    flat_discount_rate = 0.10
    minimum_margin = 0.25

    scenarios = []

    details = []

    scenario_rules = {
        "Baseline": "none",
        "Flat 10% Promotion": "all",
        "Smart Guardrail": "eligible_categories"
    }

    # ---------------------------------------
    # STEP 3: Simulate each strategy
    # ---------------------------------------

    for scenario, rule in scenario_rules.items():

        result = df.copy()

        if rule == "none":

            result["simulated_discount"] = 0

        elif rule == "all":

            result["simulated_discount"] = (
                result["revenue"] * flat_discount_rate
            )

        elif rule == "eligible_categories":

            eligible = (
                result["category_margin_pct"]
                >= minimum_margin
            )

            result["simulated_discount"] = (
                result["revenue"]
                * flat_discount_rate
                * eligible.astype(int)
            )

        # -----------------------------------
        # STEP 4: Calculate simulated results
        # -----------------------------------

        result["simulated_revenue"] = (
            result["revenue"]
            - result["simulated_discount"]
        )

        result["simulated_profit"] = (
            result["simulated_revenue"]
            - result["estimated_cost"]
        )

        result["simulated_margin_pct"] = (
            result["simulated_profit"]
            / result["simulated_revenue"].replace(0, float("nan"))
            * 100
        )

        # -----------------------------------
        # STEP 5: Scenario-level summary
        # -----------------------------------

        revenue = result["simulated_revenue"].sum()

        profit = result["simulated_profit"].sum()

        cost = result["estimated_cost"].sum()

        discount = result["simulated_discount"].sum()

        baseline_profit = df["net_margin"].sum()

        baseline_revenue = df["revenue"].sum()

        profit_impact = profit - baseline_profit

        margin_pct = (
            profit / revenue * 100
            if revenue else 0
        )

        scenarios.append({

            "scenario": scenario,

            "revenue": round(revenue, 2),

            "estimated_cost": round(cost, 2),

            "discount": round(discount, 2),

            "profit": round(profit, 2),

            "margin_pct": round(margin_pct, 2),

            "profit_impact": round(profit_impact, 2),

            "profit_impact_pct": round(
                profit_impact / baseline_profit * 100,
                2
            ) if baseline_profit else 0

        })

        # -----------------------------------
        # STEP 6: Category-level scenario data
        # -----------------------------------

        category_result = (
            result.groupby("category")
            .agg(
                revenue=("simulated_revenue", "sum"),
                estimated_cost=("estimated_cost", "sum"),
                discount=("simulated_discount", "sum"),
                profit=("simulated_profit", "sum")
            )
            .reset_index()
        )

        category_result["scenario"] = scenario

        category_result["margin_pct"] = (
            category_result["profit"]
            / category_result["revenue"].replace(
                0, float("nan")
            )
            * 100
        )

        details.append(category_result)

    # ---------------------------------------
    # STEP 7: Export results
    # ---------------------------------------

    summary_df = pd.DataFrame(scenarios)

    detail_df = pd.concat(
        details,
        ignore_index=True
    )

    summary_path = (
        OUTPUT_DIR / "promo_scenarios.csv"
    )

    detail_path = (
        OUTPUT_DIR / "promo_scenario_detail.csv"
    )

    summary_df.to_csv(
        summary_path,
        index=False
    )

    detail_df.to_csv(
        detail_path,
        index=False
    )

    return summary_df, detail_df


def main():

    print("Starting Promo Guardrail Simulator...")

    df = load_data()

    summary, details = run_simulation(df)

    print("\nSIMULATION RESULTS")

    print(
        summary.to_string(index=False)
    )

    print("\nCATEGORY-LEVEL RESULTS")

    print(
        details.head(10).to_string(index=False)
    )

    print("\nFiles saved successfully!")

    print("promo_scenarios.csv")

    print("promo_scenario_detail.csv")


if __name__ == "__main__":

    main()
