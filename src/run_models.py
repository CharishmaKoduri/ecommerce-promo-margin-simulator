
import duckdb

from config import ROOT_DIR, OUTPUT_DIR


def run_models():

    con = duckdb.connect(
        str(ROOT_DIR / "analytics.duckdb")
    )

    print("Starting SQL analytics...")

    # Execute SQL models
    sql_path = (
        ROOT_DIR / "sql" / "analytics_models.sql"
    )

    sql_query = sql_path.read_text(
        encoding="utf-8"
    )

    con.execute(sql_query)

    print("SQL models executed successfully!")

    # Export all completed models
    models = [
        "cohort_retention",
        "margin_leakage",
        "customer_rfm"
    ]

    for model in models:

        result = con.execute(
            f"SELECT * FROM {model}"
        ).df()

        output_path = (
            OUTPUT_DIR / f"{model}.csv"
        )

        result.to_csv(
            output_path,
            index=False
        )

        print(f"\n{model} exported successfully!")

        print("Rows:", len(result))

        print(result.head(5).to_string(index=False))

    con.close()

    print("\nAll SQL models completed!")


if __name__ == "__main__":
    run_models()
