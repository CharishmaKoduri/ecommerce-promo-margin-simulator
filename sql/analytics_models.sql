
-- =====================================================
-- PROJECT: E-COMMERCE PROMO MARGIN SIMULATOR
-- MODEL 1: CUSTOMER COHORT RETENTION
-- =====================================================

CREATE OR REPLACE TABLE cohort_retention AS

-- STEP 1: Get unique customer orders
WITH customer_orders AS (

    SELECT DISTINCT
        customer_unique_id,
        order_id,
        CAST(order_date AS DATE) AS order_date

    FROM read_csv_auto(
        'data/processed/fact_orders.csv'
    )
),

-- STEP 2: Find each customer's first purchase
first_purchase AS (

    SELECT
        customer_unique_id,
        order_id,
        order_date,

        MIN(order_date) OVER (
            PARTITION BY customer_unique_id
        ) AS first_order_date

    FROM customer_orders
),

-- STEP 3: Assign acquisition cohort and activity month
cohort_data AS (

    SELECT
        customer_unique_id,
        order_id,

        DATE_TRUNC(
            'month',
            first_order_date
        ) AS cohort_month,

        DATE_TRUNC(
            'month',
            order_date
        ) AS activity_month,

        DATE_DIFF(
            'month',

            DATE_TRUNC(
                'month',
                first_order_date
            ),

            DATE_TRUNC(
                'month',
                order_date
            )

        ) AS cohort_index

    FROM first_purchase
),

-- STEP 4: Calculate original cohort size
cohort_sizes AS (

    SELECT
        cohort_month,

        COUNT(DISTINCT customer_unique_id)
            AS cohort_size

    FROM cohort_data

    GROUP BY cohort_month
),

-- STEP 5: Calculate monthly active customers
monthly_activity AS (

    SELECT
        cohort_month,
        cohort_index,

        COUNT(DISTINCT customer_unique_id)
            AS active_customers

    FROM cohort_data

    GROUP BY
        cohort_month,
        cohort_index
)

-- STEP 6: Calculate retention percentage
SELECT

    a.cohort_month,

    a.cohort_index,

    s.cohort_size,

    a.active_customers,

    ROUND(
        100.0 * a.active_customers
        / NULLIF(s.cohort_size, 0),
        2
    ) AS retention_rate

FROM monthly_activity a

JOIN cohort_sizes s

    ON a.cohort_month = s.cohort_month

ORDER BY
    a.cohort_month,
    a.cohort_index;

-- =====================================================
-- MODEL 2: CATEGORY MARGIN LEAKAGE ANALYSIS
-- =====================================================

CREATE OR REPLACE TABLE margin_leakage AS

-- STEP 1: Calculate category financial metrics
WITH category_metrics AS (

    SELECT

        category,

        SUM(revenue) AS total_revenue,

        SUM(discount_amount) AS total_discount,

        SUM(estimated_cost) AS total_cost,

        SUM(net_margin) AS total_margin,

        COUNT(DISTINCT order_id) AS total_orders,

        COUNT(DISTINCT customer_unique_id)
            AS total_customers

    FROM read_csv_auto(
        'data/processed/fact_orders.csv'
    )

    GROUP BY category
),

-- STEP 2: Calculate customer repeat behavior
customer_category AS (

    SELECT

        category,

        customer_unique_id,

        COUNT(DISTINCT order_id)
            AS customer_orders

    FROM read_csv_auto(
        'data/processed/fact_orders.csv'
    )

    GROUP BY
        category,
        customer_unique_id
),

-- STEP 3: Calculate repeat customer metrics
repeat_metrics AS (

    SELECT

        category,

        COUNT(*) AS total_category_customers,

        SUM(
            CASE
                WHEN customer_orders > 1
                THEN 1
                ELSE 0
            END
        ) AS repeat_customers

    FROM customer_category

    GROUP BY category
)

-- STEP 4: Combine financial and customer metrics
SELECT

    c.category,

    ROUND(c.total_revenue, 2)
        AS total_revenue,

    ROUND(c.total_discount, 2)
        AS total_discount,

    ROUND(c.total_cost, 2)
        AS total_estimated_cost,

    ROUND(c.total_margin, 2)
        AS estimated_gross_profit,

    ROUND(
        100.0 * c.total_margin
        / NULLIF(c.total_revenue, 0),
        2
    ) AS margin_pct,

    c.total_orders,

    c.total_customers,

    ROUND(
        c.total_revenue
        / NULLIF(c.total_orders, 0),
        2
    ) AS average_order_value,

    ROUND(
        100.0 * r.repeat_customers
        / NULLIF(r.total_category_customers, 0),
        2
    ) AS repeat_customer_rate,

    CASE

        WHEN c.total_margin
             / NULLIF(c.total_revenue, 0) < 0.15
            THEN 'HIGH RISK'

        WHEN c.total_margin
             / NULLIF(c.total_revenue, 0) < 0.25
            THEN 'MEDIUM RISK'

        ELSE 'HEALTHY'

    END AS margin_risk

FROM category_metrics c

JOIN repeat_metrics r

    ON c.category = r.category

ORDER BY margin_pct ASC;

-- =====================================================
-- MODEL 3: CUSTOMER RFM SEGMENTATION
-- =====================================================

CREATE OR REPLACE TABLE customer_rfm AS

-- STEP 1: Create customer-level order data
WITH customer_orders AS (

    SELECT

        customer_unique_id,
        order_id,

        CAST(order_date AS DATE) AS order_date,

        SUM(revenue) AS order_revenue

    FROM read_csv_auto(
        'data/processed/fact_orders.csv'
    )

    GROUP BY
        customer_unique_id,
        order_id,
        CAST(order_date AS DATE)
),

-- STEP 2: Calculate customer RFM metrics
rfm_metrics AS (

    SELECT

        customer_unique_id,

        DATE_DIFF(
            'day',
            MAX(order_date),
            (SELECT MAX(order_date) + INTERVAL '1 day'
             FROM customer_orders)
        ) AS recency,

        COUNT(DISTINCT order_id) AS frequency,

        SUM(order_revenue) AS monetary

    FROM customer_orders

    GROUP BY customer_unique_id
),

-- STEP 3: Assign RFM scores using window functions
rfm_scores AS (

    SELECT

        *,

        NTILE(5) OVER (
            ORDER BY recency DESC
        ) AS r_score,

        NTILE(5) OVER (
            ORDER BY frequency ASC
        ) AS f_score,

        NTILE(5) OVER (
            ORDER BY monetary ASC
        ) AS m_score

    FROM rfm_metrics
),

-- STEP 4: Calculate combined RFM score
rfm_combined AS (

    SELECT

        *,

        r_score + f_score + m_score
            AS rfm_total_score,

        CAST(r_score AS VARCHAR)
        || CAST(f_score AS VARCHAR)
        || CAST(m_score AS VARCHAR)
            AS rfm_score

    FROM rfm_scores
)

-- STEP 5: Assign customer segments
SELECT

    customer_unique_id,

    recency,

    frequency,

    ROUND(monetary, 2) AS monetary,

    r_score,

    f_score,

    m_score,

    rfm_score,

    rfm_total_score,

    CASE

        WHEN r_score >= 4
             AND f_score >= 4
            THEN 'Champions'

        WHEN f_score >= 4
            THEN 'Loyal Customers'

        WHEN r_score >= 4
             AND f_score <= 2
            THEN 'Recent Customers'

        WHEN r_score <= 2
             AND f_score >= 3
            THEN 'At Risk'

        WHEN r_score <= 2
             AND f_score <= 2
            THEN 'Hibernating'

        WHEN r_score >= 3
             AND f_score >= 2
            THEN 'Potential Loyalists'

        ELSE 'Regular Customers'

    END AS customer_segment

FROM rfm_combined

ORDER BY rfm_total_score DESC;
