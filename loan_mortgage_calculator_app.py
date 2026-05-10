"""
Loan / Mortgage Calculator
Run with: streamlit run loan_mortgage_calculator_app.py

This app calculates:
- Monthly loan repayment
- Total repayment
- Total interest
- Amortization schedule
"""

import streamlit as st
import pandas as pd

st.set_page_config(page_title="Loan & Mortgage Calculator", page_icon="🏦", layout="wide")

st.title("🏦 Loan & Mortgage Calculator")
st.write("A practical financial engineering starter project: time value of money and loan amortization.")

# -----------------------------
# 1. User inputs
# -----------------------------
st.sidebar.header("Loan Inputs")

principal = st.sidebar.number_input(
    "Loan amount / Principal",
    min_value=0.0,
    value=500_000.0,
    step=10_000.0,
)

annual_rate = st.sidebar.number_input(
    "Annual interest rate (%)",
    min_value=0.0,
    value=11.75,
    step=0.25,
)

years = st.sidebar.number_input(
    "Loan term (years)",
    min_value=1,
    value=20,
    step=1,
)

extra_payment = st.sidebar.number_input(
    "Extra monthly payment",
    min_value=0.0,
    value=0.0,
    step=100.0,
)

# -----------------------------
# 2. Core calculations
# -----------------------------
monthly_rate = annual_rate / 100 / 12
number_of_payments = years * 12

if monthly_rate == 0:
    monthly_payment = principal / number_of_payments
else:
    monthly_payment = principal * (
        monthly_rate * (1 + monthly_rate) ** number_of_payments
    ) / ((1 + monthly_rate) ** number_of_payments - 1)

monthly_payment_with_extra = monthly_payment + extra_payment

# -----------------------------
# 3. Build amortization schedule
# -----------------------------
balance = principal
schedule = []
month = 1

while balance > 0 and month <= number_of_payments + 1000:
    interest_payment = balance * monthly_rate
    principal_payment = monthly_payment_with_extra - interest_payment

    if principal_payment > balance:
        principal_payment = balance
        actual_payment = interest_payment + principal_payment
    else:
        actual_payment = monthly_payment_with_extra

    balance -= principal_payment

    schedule.append({
        "Month": month,
        "Payment": round(actual_payment, 2),
        "Interest": round(interest_payment, 2),
        "Principal": round(principal_payment, 2),
        "Remaining Balance": round(max(balance, 0), 2),
    })

    month += 1

amortization_df = pd.DataFrame(schedule)

total_repayment = amortization_df["Payment"].sum()
total_interest = amortization_df["Interest"].sum()
months_to_payoff = len(amortization_df)
years_to_payoff = months_to_payoff / 12

# -----------------------------
# 4. Display key outputs
# -----------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("Monthly Payment", f"R{monthly_payment:,.2f}")
col2.metric("Total Repayment", f"R{total_repayment:,.2f}")
col3.metric("Total Interest", f"R{total_interest:,.2f}")
col4.metric("Payoff Time", f"{years_to_payoff:.1f} years")

st.divider()

# -----------------------------
# 5. Charts and table
# -----------------------------
st.subheader("Remaining Loan Balance Over Time")
st.line_chart(amortization_df.set_index("Month")[["Remaining Balance"]])

st.subheader("Amortization Schedule")
st.dataframe(amortization_df, use_container_width=True)

# -----------------------------
# 6. Download option
# -----------------------------
csv = amortization_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download amortization schedule as CSV",
    data=csv,
    file_name="amortization_schedule.csv",
    mime="text/csv",
)