# E-Commerce Promo Margin & Cohort Retention Simulator

## Executive Summary

### Project Objective
Analyze e-commerce customer retention, category-level profitability, and promotional discount strategies using the Olist Brazilian E-Commerce dataset.

### Key Financial Findings

| Metric | Baseline | Flat 10% Promotion | Smart Guardrail |
|---|---:|---:|---:|
| Revenue | R$13,221,498.11 | R$11,899,348.30 | R$12,007,209.82 |
| Estimated Profit | R$4,669,531.30 | R$3,347,381.49 | R$3,455,243.01 |
| Discount | R$0.00 | R$1,322,149.81 | R$1,214,288.29 |
| Profit Margin | 35.32% | 28.13% | 28.78% |

### Key Business Insights

1. A flat 10% promotion reduces modeled profit by 28.31% compared with baseline.
2. The Smart Guardrail strategy protects approximately R$107,861 in additional profit compared with the flat promotion.
3. Smart Guardrail reduces discount expenditure by approximately 8.06%.
4. Category-level cost assumptions create differentiated modeled margins, helping identify categories that may be unsuitable for broad discounting.

### Recommendation

Use margin-based discount eligibility rather than applying a uniform promotional discount across every category. Evaluate category profitability before approving promotional campaigns.

### Assumptions and Limitations

- Historical promotional discount data is unavailable in the Olist dataset.
- Actual supplier COGS is unavailable; category-level cost ratios are illustrative modeling assumptions.
- Sales volume is held constant across scenarios.
- The simulation does not estimate demand uplift, price elasticity, or causal promotional effects.
- Results represent scenario analysis, not actual historical promotional performance.

### Technology Stack

Python, Pandas, DuckDB SQL, Power BI, and the Olist Brazilian E-Commerce dataset.