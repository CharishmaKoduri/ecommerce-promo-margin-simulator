# E-Commerce Promo Margin & Cohort Retention Simulator

## Project Overview
An end-to-end e-commerce analytics project built using Python, SQL, and Tableau Public to analyze customer retention, category profitability, and promotional pricing strategies.

## Business Objectives
- Analyze customer retention using cohort analysis.
- Identify profitable and low-margin product categories.
- Segment customers using RFM analysis.
- Simulate promotional discount strategies.
- Evaluate how margin-based discount guardrails protect modeled profit.

## Tech Stack
- Python
- SQL
- DuckDB
- Pandas
- Tableau Public
- Git and GitHub

## Key Analyses
1. Customer Cohort Retention Analysis
2. Category Profitability Analysis
3. RFM Customer Segmentation
4. Promotional Scenario Simulation

## Promotion Simulation Results

| Scenario | Estimated Profit |
|---|---:|
| Baseline | R$ 4,669,531.30 |
| Flat 10% Promotion | R$ 3,347,381.49 |
| Smart Guardrail | R$ 3,455,243.01 |

Smart Guardrail protects approximately R$107,861.52 more modeled profit than the flat 10% promotion scenario.

## Tableau Public Dashboards

Explore the interactive dashboards:

1. **Executive Overview:** [View Dashboard](https://public.tableau.com/shared/YXBCSB75Y?:display_count=n&:origin=viz_share_link)
2. **Customer Retention & RFM Analysis:** [View Dashboard](https://public.tableau.com:9443/views/Book1_17960540806000/CustomerRetentionRFMAnalysis?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)
3. **Category Profitability Analysis:** [View Dashboard](https://public.tableau.com:9443/views/Book1_17960540806000/CategoryProfitabilityDashboard?:language=en-US&publish=yes&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)
4. **Promo Guardrail Simulator:** [View Dashboard](https://public.tableau.com:9443/views/Book1_17960540806000/PromoGuardrailDashboard?:language=en-US&publish=yes&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

## Important Assumptions and Limitations
- Product costs are illustrative estimates, not actual supplier costs.
- Historical promotional discount data was unavailable.
- Promotion simulations assume unchanged order volume.
- Results are hypothetical scenario comparisons, not measured campaign outcomes.