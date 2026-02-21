import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

DB_NAME = "database.db"

# -------------------------
# Database Initialization
# -------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            type TEXT,
            category TEXT,
            amount REAL,
            description TEXT
        )
    """)
    conn.commit()
    conn.close()

# -------------------------
# Add Transaction
# -------------------------
def add_transaction(date, t_type, category, amount, description):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO transactions (date, type, category, amount, description)
        VALUES (?, ?, ?, ?, ?)
    """, (date, t_type, category, amount, description))
    conn.commit()
    conn.close()

# -------------------------
# Fetch Data
# -------------------------
def get_transactions():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM transactions", conn)
    conn.close()
    return df

# -------------------------
# Insert Sample Data
# -------------------------
def insert_sample_data():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    sample_data = [
        # January
        ("2026-01-01", "income", "Salary", 5000, "Monthly Salary"),
        ("2026-01-03", "expense", "Rent", 1200, "Apartment Rent"),
        ("2026-01-05", "expense", "Groceries", 350, "Supermarket"),
        ("2026-01-08", "expense", "Transport", 120, "Fuel"),
        ("2026-01-10", "expense", "Entertainment", 200, "Movies"),
        ("2026-01-15", "income", "Freelance", 800, "Website project"),
        ("2026-01-18", "expense", "Utilities", 180, "Electricity bill"),
        ("2026-01-22", "expense", "Dining", 150, "Restaurant"),
        ("2026-01-25", "expense", "Shopping", 300, "Clothes"),

        # February
        ("2026-02-01", "income", "Salary", 5000, "Monthly Salary"),
        ("2026-02-02", "expense", "Rent", 1200, "Apartment Rent"),
        ("2026-02-05", "expense", "Groceries", 400, "Supermarket"),
        ("2026-02-09", "expense", "Internet", 80, "WiFi bill"),
        ("2026-02-11", "income", "Bonus", 1000, "Performance Bonus"),
        ("2026-02-15", "expense", "Medical", 250, "Doctor visit"),
        ("2026-02-18", "expense", "Transport", 150, "Fuel"),
        ("2026-02-22", "expense", "Dining", 220, "Restaurant"),
        ("2026-02-25", "expense", "Subscriptions", 50, "Netflix/Spotify"),
    ]

    c.executemany("""
        INSERT INTO transactions (date, type, category, amount, description)
        VALUES (?, ?, ?, ?, ?)
    """, sample_data)

    conn.commit()
    conn.close()

# -------------------------
# Streamlit UI
# -------------------------
st.set_page_config(page_title="Smart Finance Tracker", layout="wide")
st.title("💰 Smart Finance Tracker")

init_db()

# -------------------------
# Database Tools (BUTTON ADDED HERE)
# -------------------------
st.sidebar.header("🗂 Database Tools")

if st.sidebar.button("Insert Sample Data"):
    insert_sample_data()
    st.sidebar.success("Sample Data Inserted!")

# -------------------------
# Sidebar - Add Transaction
# -------------------------
st.sidebar.header("➕ Add Transaction")

date = st.sidebar.date_input("Date", datetime.now())
t_type = st.sidebar.selectbox("Type", ["income", "expense"])
category = st.sidebar.text_input("Category")
amount = st.sidebar.number_input("Amount", min_value=0.0)
description = st.sidebar.text_input("Description")

if st.sidebar.button("Add Transaction"):
    if category and amount > 0:
        add_transaction(str(date), t_type, category, amount, description)
        st.sidebar.success("Transaction Added!")
    else:
        st.sidebar.error("Please fill required fields")

# -------------------------
# Sidebar - Budget
# -------------------------
st.sidebar.header("💵 Set Monthly Budget")
budget = st.sidebar.number_input("Monthly Budget", min_value=0.0)

# -------------------------
# Main Dashboard
# -------------------------
df = get_transactions()

if not df.empty:
    df["date"] = pd.to_datetime(df["date"])
    current_month = datetime.now().strftime("%Y-%m")
    df_month = df[df["date"].dt.strftime("%Y-%m") == current_month]

    income = df_month[df_month["type"] == "income"]["amount"].sum()
    expense = df_month[df_month["type"] == "expense"]["amount"].sum()
    savings = income - expense

    col1, col2, col3 = st.columns(3)
    col1.metric("💰 Income", f"${income:.2f}")
    col2.metric("💸 Expense", f"${expense:.2f}")
    col3.metric("💵 Savings", f"${savings:.2f}")

    if budget > 0:
        if expense > budget:
            st.error("⚠ Budget Exceeded!")
        else:
            st.success(f"Remaining Budget: ${budget - expense:.2f}")

    st.subheader("📊 Expense Distribution")

    expense_data = df_month[df_month["type"] == "expense"]
    if not expense_data.empty:
        category_sum = expense_data.groupby("category")["amount"].sum()

        fig, ax = plt.subplots()
        ax.pie(category_sum, labels=category_sum.index, autopct="%1.1f%%")
        ax.set_ylabel("")
        st.pyplot(fig)
    else:
        st.info("No expense data for this month.")

    st.subheader("📋 All Transactions")
    st.dataframe(df)

else:
    st.info("No transactions found. Add one from the sidebar.")