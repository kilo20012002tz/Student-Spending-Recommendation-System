#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Streamlit-ready allowance recommendation app
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

# --- Constants (keep your original averages) ---
AVG_ALLOWANCE = 13908.39
AVG_FOOD = 35.97
AVG_EATING_OUT = 2.09
AVG_SAVING = 9.38

# ============================================================
# RECOMMENDATION MODEL
# ============================================================
def recommend(allowance, food_pct, eating_out, saving_pct, category):
    rec = []
    rec.append("---- PERSONALIZED ALLOWANCE RECOMMENDATION ----\n")

    # 1. MONTHLY ALLOWANCE COMPARISON
    if allowance < AVG_ALLOWANCE:
        rec.append(f"• Your allowance (₹{allowance:.0f}) is below the student average (₹{AVG_ALLOWANCE:.0f}).")
        rec.append("  Consider stricter budgeting and minimizing optional expenses.\n")
    else:
        rec.append(f"• Your allowance (₹{allowance:.0f}) is above average.")
        rec.append("  You should allocate more towards savings or investment.\n")

    # 2. FOOD SPENDING ANALYSIS
    if food_pct > AVG_FOOD:
        rec.append(f"• You spend {food_pct:.1f}% on food, higher than average ({AVG_FOOD:.1f}%).")
        rec.append("  → Reduce eating out / manage meal planning to save money.\n")
    else:
        rec.append(f"• Your food spending ({food_pct:.1f}%) is within the ideal limit.\n")

    # 3. EATING OUT FREQUENCY
    if eating_out > AVG_EATING_OUT:
        rec.append(f"• You eat out {eating_out} times per week, above average ({AVG_EATING_OUT:.1f}).")
        rec.append("  → Try reducing to 1–2 outings per week.\n")
    else:
        rec.append(f"• Your eating-out frequency ({eating_out}/week) is well-managed.\n")

    # 4. SAVINGS ANALYSIS
    if saving_pct < AVG_SAVING:
        rec.append(f"• You save only {saving_pct:.1f}%, below average saving ({AVG_SAVING:.1f}%).")
        suggested_save = max(10, AVG_SAVING)   # minimum 10%
        amount = (suggested_save/100) * allowance
        rec.append(f"  → Try saving at least {suggested_save}% = ₹{amount:.0f} per month.\n")
    else:
        rec.append(f"• Your savings {saving_pct:.1f}% are above student average. Good job!\n")

    # 5. MOST SPENT CATEGORY RECOMMENDATION
    rec.append(f"• You spend the most on **{category}**.")
    if category.lower() == "food":
        rec.append("  → Track meal spending, reduce snacks & outings.")
    elif category.lower() == "shopping":
        rec.append("  → Set a monthly shopping limit and avoid impulse buying.")
    elif category.lower() == "transport":
        rec.append("  → Switch to cheaper commute options if possible.")
    elif category.lower() == "entertainment":
        rec.append("  → Reduce parties/outings; consider low-cost alternatives.")
    elif category.lower() == "subscriptions":
        rec.append("  → Cancel unused subscriptions to save 200–500/month.")
    else:
        rec.append("  → Review this category to find possible savings.\n")

    rec.append("\n---- SUMMARY ----")
    rec.append("✔ Reduce unnecessary expenses by 10–15% to stay within ideal budget.")
    rec.append("✔ Maintain essential spending (food, transport).")
    rec.append("✔ Increase savings to at least 10–12% monthly.")
    rec.append("✔ Avoid lifestyle-impacting changes; reduce only non-essential expenses.\n")

    # join using Markdown-friendly newlines
    return "\n\n".join(rec)


# ============================================================
# STREAMLIT UI
# ============================================================

st.set_page_config(page_title="Allowance Recommendation", layout="centered")
st.title("Allowance Recommendation System")

st.markdown(
    """
    Enter your monthly allowance and spending details below. This tool gives quick, actionable recommendations
    based on student averages.
    """
)

# Attempt to load dataset to populate category dropdown (optional)
def find_csv():
    # tries to find a Student_Spending* CSV in working dir
    candidates = list(Path(".").glob("Student_Spending*")) + list(Path(".").glob("*.csv"))
    return candidates[0] if candidates else None

csv_file = find_csv()
df = None
if csv_file:
    try:
        df = pd.read_csv(csv_file)
    except Exception:
        df = None

# Build category options
if df is not None and "Category" in df.columns:
    categories = sorted(df["Category"].dropna().astype(str).unique().tolist())
else:
    # fallback list
    categories = ["Food", "Shopping", "Transport", "Entertainment", "Subscriptions", "Other"]

# INPUTS (sidebar recommended)
st.sidebar.header("Your inputs")
monthly_allowance = st.sidebar.number_input(
    "Monthly allowance (₹)", min_value=0.0, value=10000.0, step=500.0, format="%.2f"
)

food_pct = st.sidebar.number_input(
    "Food spending (%)", min_value=0.0, max_value=100.0, value=30.0, step=0.5, format="%.2f"
)

eating_out = st.sidebar.number_input(
    "Eating out frequency (per week)", min_value=0, max_value=31, value=2, step=1
)
# Ensure integer for frequency
eating_out = int(eating_out)

saving_pct = st.sidebar.number_input(
    "Savings percentage (%)", min_value=0.0, max_value=100.0, value=10.0, step=0.5, format="%.2f"
)

category = st.sidebar.selectbox(
    "Which category do you spend the most on?", options=categories
)

# Button to generate recommendation
if st.sidebar.button("Get Recommendation"):
    output_md = recommend(monthly_allowance, food_pct, eating_out, saving_pct, category)
    # Use markdown to render bold/line breaks nicely
    st.header("Recommendations")
    st.markdown(output_md)
else:
    st.info("Fill inputs in the sidebar and click **Get Recommendation** to see personalized advice.")
