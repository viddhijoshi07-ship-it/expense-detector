"""CSV storage for expenses."""
from pathlib import Path
import pandas as pd

FILE = Path(__file__).with_name("expenses.csv")
COLUMNS = ["id", "date", "description", "amount", "category", "corrected"]


def load():
    if not FILE.exists():
        return pd.DataFrame(columns=COLUMNS).astype({"corrected": bool})
    return pd.read_csv(FILE)


def save(df):
    df.to_csv(FILE, index=False)


def add(row):
    df = load()
    row["id"] = 1 if df.empty else int(df["id"].max()) + 1
    new = pd.DataFrame([row], columns=COLUMNS)
    save(new if df.empty else pd.concat([df, new], ignore_index=True))
    return row


def update_category(expense_id, category):
    df = load()
    match = df["id"] == expense_id
    df.loc[match, ["category", "corrected"]] = [category, True]
    save(df)
    return bool(match.any())


def delete(expense_id):
    df = load()
    save(df[df["id"] != expense_id])
    return bool((df["id"] == expense_id).any())
