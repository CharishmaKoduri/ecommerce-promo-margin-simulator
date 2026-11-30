
import logging
import pandas as pd
import numpy as np

from config import (
    RAW_DIR,
    PROCESSED_DIR,
    CATEGORY_COST_RATIOS,
    DEFAULT_COST_RATIO,
    VALID_ORDER_STATUSES
)

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

def load_data():
    orders = pd.read_csv(
        RAW_DIR / "olist_orders_dataset.csv"
    )

    items = pd.read_csv(
        RAW_DIR / "olist_order_items_dataset.csv"
    )

    customers = pd.read_csv(
        RAW_DIR / "olist_customers_dataset.csv"
    )

    products = pd.read_csv(
        RAW_DIR / "olist_products_dataset.csv"
    )

    return orders, items, customers, products


def validate_columns(df, required, table_name):
    missing = set(required) - set(df.columns)

    if missing:
        raise ValueError(
            f"{table_name} missing columns: {missing}"
        )


def build_fact_orders():

    orders, items, customers, products = load_data()

    # 1. Validate source structures
    validate_columns(
        orders,
        [
            "order_id",
            "customer_id",
            "order_status",
            "order_purchase_timestamp"
        ],
        "orders"
    )

    validate_columns(
        items,
        [
            "order_id",
            "product_id",
            "price",
            "freight_value",
            "order_item_id"
        ],
        "order_items"
    )

    validate_columns(
        customers,
        ["customer_id", "customer_unique_id"],
        "customers"
    )

    validate_columns(
        products,
        ["product_id", "product_category_name"],
        "products"
    )

    # 2. Remove duplicate source keys
    orders = orders.drop_duplicates("order_id")
    customers = customers.drop_duplicates("customer_id")
    products = products.drop_duplicates("product_id")

    initial_items = len(items)

    # 3. Convert numerical fields
    items["price"] = pd.to_numeric(
        items["price"], errors="coerce"
    )

    items["freight_value"] = pd.to_numeric(
        items["freight_value"], errors="coerce"
    )

    # 4. Remove invalid transaction values
    invalid_values = (
        items["price"].isna()
        | (items["price"] < 0.01)
        | items["freight_value"].isna()
        | (items["freight_value"] < 0)
    )

    invalid_count = invalid_values.sum()

    items = items.loc[~invalid_values].copy()

    logging.info(
        "Invalid item rows removed: %s",
        invalid_count
    )

    # Olist does not provide a quantity column.
    # Each order_item_id represents one purchased
    # product line, with quantity treated as 1
    # for this dataset's transaction model.

    items["quantity"] = 1

    # 5. Parse order timestamps
    orders["order_purchase_timestamp"] = pd.to_datetime(
        orders["order_purchase_timestamp"],
        errors="coerce"
    )

    invalid_dates = orders[
        "order_purchase_timestamp"
    ].isna()

    logging.info(
        "Orders with invalid dates: %s",
        invalid_dates.sum()
    )

    orders = orders.loc[~invalid_dates].copy()

    # 6. Keep completed orders only
    orders = orders[
        orders["order_status"].isin(
            VALID_ORDER_STATUSES
        )
    ].copy()

    logging.info(
        "Delivered orders retained: %s",
        len(orders)
    )

    # 7. Join transactions with orders
    df = items.merge(
        orders[
            [
                "order_id",
                "customer_id",
                "order_purchase_timestamp"
            ]
        ],
        on="order_id",
        how="inner",
        validate="many_to_one"
    )

    # 8. Join customer identifiers
    df = df.merge(
        customers[
            ["customer_id", "customer_unique_id"]
        ],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # 9. Join product categories
    df = df.merge(
        products[
            ["product_id", "product_category_name"]
        ],
        on="product_id",
        how="left",
        validate="many_to_one"
    )

    # 10. Handle missing values
    df["customer_unique_id"] = (
        df["customer_unique_id"].fillna(
            df["customer_id"]
        )
    )

    df["category"] = (
        df["product_category_name"]
        .fillna("other")
        .astype(str)
        .str.strip()
        .str.lower()
        .replace("", "other")
    )

    # 11. Calculate transaction revenue
    df["revenue"] = (
        df["price"] * df["quantity"]
    )

    # No historical discount field exists in Olist
    df["discount_amount"] = 0.0

    # 12. Estimate COGS
    df["cost_ratio"] = df["category"].map(
        CATEGORY_COST_RATIOS
    ).fillna(DEFAULT_COST_RATIO)

    df["estimated_cost"] = (
        df["revenue"] * df["cost_ratio"]
    )

    # 13. Calculate modeled margin
    df["net_margin"] = (
        df["revenue"]
        - df["discount_amount"]
        - df["estimated_cost"]
    )

    df["margin_pct"] = np.where(
        df["revenue"] > 0,
        df["net_margin"] / df["revenue"],
        0
    )

    # 14. Create analytical date
    df["order_date"] = (
        df["order_purchase_timestamp"].dt.date
    )

    # 15. Aggregate to order-category grain
    fact = (
        df.groupby(
            [
                "order_id",
                "customer_id",
                "customer_unique_id",
                "order_date",
                "category"
            ],
            as_index=False
        )
        .agg(
            revenue=("revenue", "sum"),
            discount_amount=("discount_amount", "sum"),
            estimated_cost=("estimated_cost", "sum"),
            freight_value=("freight_value", "sum")
        )
    )

    fact["net_margin"] = (
        fact["revenue"]
        - fact["discount_amount"]
        - fact["estimated_cost"]
    )

    fact["margin_pct"] = np.where(
        fact["revenue"] > 0,
        fact["net_margin"] / fact["revenue"],
        0
    )

    # 16. Final validation
    assert fact["order_id"].notna().all()
    assert fact["customer_unique_id"].notna().all()
    assert fact["revenue"].ge(0).all()

    # 17. Export
    output_path = PROCESSED_DIR / "fact_orders.csv"

    fact.to_csv(output_path, index=False)

    logging.info(
        "Initial item rows: %s",
        initial_items
    )

    logging.info(
        "Final analytical rows: %s",
        len(fact)
    )

    logging.info(
        "Total revenue: %.2f",
        fact["revenue"].sum()
    )

    logging.info(
        "Total estimated margin: %.2f",
        fact["net_margin"].sum()
    )

    logging.info(
        "Saved fact table: %s",
        output_path
    )

    return fact


if __name__ == "__main__":
    build_fact_orders()
