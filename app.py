import sqlite3
import streamlit as st

# 1️⃣ DB setup --------------------------------------------------------------
conn = sqlite3.connect("budget.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS income (id INTEGER PRIMARY KEY, amount INTEGER)")
cur.execute("CREATE TABLE IF NOT EXISTS envelopes (id INTEGER PRIMARY KEY, name TEXT, balance INTEGER)")
conn.commit()

# 2️⃣ Helper functions ------------------------------------------------------
def get_income():
    row = cur.execute("SELECT COALESCE(SUM(amount),0) FROM income").fetchone()
    return row[0] if row else 0

def list_envelopes():
    return cur.execute("SELECT id, name, balance FROM envelopes").fetchall()

def add_income(amt):
    cur.execute("INSERT INTO income(amount) VALUES (?)", (amt,))
    conn.commit()

def add_envelope(name):
    cur.execute("INSERT INTO envelopes(name,balance) VALUES (?,0)", (name,))
    conn.commit()

def move_to_envelope(env_id, amt):
    cur.execute("UPDATE envelopes SET balance = balance + ? WHERE id = ?", (amt, env_id))
    cur.execute("INSERT INTO income(amount) VALUES (?)", (-amt,))
    conn.commit()

def spend(env_id, amt):
    cur.execute("UPDATE envelopes SET balance = balance - ? WHERE id = ?", (amt, env_id))
    conn.commit()

# 3️⃣ Streamlit UI ----------------------------------------------------------
st.set_page_config(page_title="Envelope Budget", layout="wide")
st.title("📦  Envelope Budgeting")

income = get_income()
st.metric("Unallocated Income", income)

# -- column layout
col1, col2 = st.columns(2, gap="large")

with col1:  # Income + envelopes
    st.header("Add income")
    inc = st.number_input("Amount", min_value=0, step=1, key="add_inc")
    if st.button("➕ Add Income"):
        add_income(inc)
        st.rerun()

    st.header("Envelopes")
    for _id, name, bal in list_envelopes():
        st.write(f"**{name}** – ₹ {bal}")

    new_env = st.text_input("New envelope name")
    if st.button("📂 Create Envelope") and new_env:
        add_envelope(new_env)
        st.rerun()

with col2:  # Move & spend
    st.header("Move income → envelope")
    env_options = {f"{name} (₹{bal})": _id for _id, name, bal in list_envelopes()}
    if env_options:
        target = st.selectbox("Choose envelope", list(env_options.keys()))
        amt = st.number_input("Amount to move", min_value=0, step=1, key="move_amt")
        if st.button("📤 Move"):
            move_to_envelope(env_options[target], amt)
            st.rerun()

    st.header("Spend from envelope")
    env_options2 = {f"{name} (₹{bal})": _id for _id, name, bal in list_envelopes()}
    if env_options2:
        spend_from = st.selectbox("Envelope", list(env_options2.keys()))
        spend_amt = st.number_input("Spend amount", min_value=0, step=1, key="spend_amt")
        if st.button("💸 Spend"):
            spend(env_options2[spend_from], spend_amt)
            st.rerun()

