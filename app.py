
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="E-Commerce Analytics Portal",
    page_icon="📊",
    layout="wide"
)

st.title("E-Commerce Analytics Portal")

st.markdown(
    "Explore customer retention, category profitability, "
    "business performance and promotional strategies."
)

tab1, tab2, tab3, tab4 = st.tabs([
    "Executive Overview",
    "Customer Retention",
    "Category Profitability",
    "Promo Guardrail"
])

with tab1:
    components.iframe(
        "https://public.tableau.com/views/Book1_17960540806000/ExecutiveOverview?:showVizHome=no",
        height=850,
        scrolling=True
    )

with tab2:
    components.iframe(
        "https://public.tableau.com/views/Book1_17960540806000/CustomerRetentionRFMAnalysis?:showVizHome=no",
        height=850,
        scrolling=True
    )

with tab3:
    components.iframe(
        "https://public.tableau.com/views/Book1_17960540806000/CategoryProfitabilityDashboard?:showVizHome=no",
        height=850,
        scrolling=True
    )

with tab4:
    components.iframe(
        "https://public.tableau.com/views/Book1_17960540806000/PromoGuardrailDashboard?:showVizHome=no",
        height=850,
        scrolling=True
    )
