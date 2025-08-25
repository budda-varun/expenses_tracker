import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime

# -----------------------------
# File setup
# -----------------------------
DATA_FILE = "expenses.csv"

if not os.path.exists(DATA_FILE):
    df = pd.DataFrame(columns=["Date", "Category", "Amount", "Note"])
    df.to_csv(DATA_FILE, index=False)

def load_data():
    return pd.read_csv(DATA_FILE)

def save_data(date, category, amount, note):
    df = load_data()
    new_entry = {"Date": date, "Category": category, "Amount": amount, "Note": note}
    df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)

# -----------------------------
# Streamlit App
# -----------------------------
st.set_page_config(page_title="Expense Tracker", layout="wide")
st.title("💰 Personal Expense Tracker")

menu = ["Dashboard", "Add Expense", "View Expenses"]
choice = st.sidebar.selectbox("Menu", menu)

df = load_data()
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

if choice == "Dashboard":
    st.subheader("📊 Expense Dashboard")

    if not df.empty:
        # --- KPIs ---
        total_expense = df["Amount"].sum()
        this_month = df[df["Date"].dt.to_period("M") == datetime.today().strftime("%Y-%m")]["Amount"].sum()
        col1, col2 = st.columns(2)
        col1.metric("💵 Total Expenses", f"₹{total_expense:,.2f}")
        col2.metric("📅 This Month", f"₹{this_month:,.2f}")

        # --- Category Pie Chart ---
        st.markdown("### 🔹 Expense by Category")
        cat_summary = df.groupby("Category")["Amount"].sum()
        fig1, ax1 = plt.subplots()
        ax1.pie(cat_summary, labels=cat_summary.index, autopct="%1.1f%%", startangle=90)
        ax1.axis("equal")
        st.pyplot(fig1)

        # --- Monthly Trend ---
        st.markdown("### 🔹 Monthly Spending Trend")
        monthly_summary = df.groupby(df["Date"].dt.to_period("M"))["Amount"].sum()
        fig2, ax2 = plt.subplots()
        monthly_summary.plot(kind="bar", ax=ax2)
        ax2.set_ylabel("Amount (₹)")
        ax2.set_xlabel("Month")
        st.pyplot(fig2)

    else:
        st.warning("⚠️ No data yet. Please add some expenses.")

elif choice == "Add Expense":
    st.subheader("➕ Add a New Expense")
    date = st.date_input("Date", datetime.today())
    category = st.selectbox("Category", ["Food", "Travel", "Shopping", "Bills", "Other"])
    amount = st.number_input("Amount", min_value=1.0, step=1.0)
    note = st.text_area("Note (optional)")

    if st.button("Add Expense"):
        save_data(date, category, amount, note)
        st.success("✅ Expense added successfully!")

elif choice == "View Expenses":
    st.subheader("📄 All Expenses")
    st.dataframe(df)
