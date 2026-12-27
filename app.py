"""Streamlit dashboard. Run: streamlit run app.py"""
import datetime as dt

import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st

from model import CATEGORIES

API = "http://127.0.0.1:8000/expenses"
st.set_page_config(page_title="Expense Detector", layout="wide")
st.title("Expense Detector")


def call(method, url=API, **kwargs):
    try:
        response = requests.request(method, url, timeout=10, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        st.error(f"Could not reach the API. Is uvicorn running? ({error})")
        st.stop()


with st.sidebar.form("add", clear_on_submit=True):
    st.subheader("Add expense")
    description = st.text_input("Description (one sentence)")
    amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
    date = st.date_input("Date", dt.date.today())
    if st.form_submit_button("Add expense"):
        if len(description.strip()) < 2 or amount <= 0:
            st.warning("Enter a description and an amount above 0.")
        else:
            row = call("post", json={"description": description,
                                     "amount": amount,
                                     "date": date.isoformat()})
            st.success(f"Added as {row['category']} "
                       f"({row['confidence']:.0%} confidence)")

df = pd.DataFrame(call("get"))
if df.empty:
    st.info("No expenses yet. Add your first one from the sidebar.")
    st.stop()
df["date"] = pd.to_datetime(df["date"])

today = pd.Timestamp(dt.date.today())
starts = {"Today": today,
          "This week": today - pd.Timedelta(days=today.weekday()),
          "This month": today.replace(day=1)}
for column, (label, start) in zip(st.columns(4), starts.items()):
    total = df.loc[df["date"].between(start, today), "amount"].sum()
    column.metric(label, f"₹{total:,.2f}")
st.columns(4)[0].metric("All time", f"₹{df['amount'].sum():,.2f}")

period = st.radio("Show summary for", [*starts, "All time"],
                  index=2, horizontal=True)
view = df if period == "All time" else df[df["date"].between(starts[period], today)]

if view.empty:
    st.info("No expenses in this period.")
else:
    summary = view.groupby("category")["amount"].sum().sort_values(ascending=False)
    st.subheader("Category summary")
    st.dataframe(summary.rename("Amount (₹)"))
    left, right = st.columns(2)
    fig, ax = plt.subplots()
    ax.pie(summary, labels=summary.index, autopct="%1.0f%%", startangle=90)
    left.pyplot(fig)
    fig, ax = plt.subplots()
    ax.bar(summary.index, summary.values)
    ax.set_ylabel("₹")
    ax.tick_params(axis="x", rotation=45)
    right.pyplot(fig)
    plt.close("all")

st.subheader("Expense history")
st.dataframe(df.sort_values("date", ascending=False)
             [["id", "date", "description", "amount", "category"]],
             hide_index=True,
             column_config={"date": st.column_config.DateColumn("date")})

st.subheader("Fix or delete an expense")
labels = {r.id: f"#{r.id} {r.description} ({r.category})" for r in df.itertuples()}
chosen = st.selectbox("Expense", list(labels), format_func=labels.get)
category = st.selectbox("Correct category", CATEGORIES + ["Others"])
save_col, delete_col = st.columns(2)
if save_col.button("Save category"):
    call("patch", f"{API}/{chosen}", json={"category": category})
    st.rerun()
if delete_col.button("Delete expense"):
    call("delete", f"{API}/{chosen}")
    st.rerun()
