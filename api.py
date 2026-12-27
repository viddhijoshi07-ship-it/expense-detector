"""FastAPI backend. Run: uvicorn api:app --reload"""
import datetime as dt
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import model
import storage

app = FastAPI(title="Expense Detector")
Category = Literal[tuple(model.CATEGORIES + ["Others"])]


class Expense(BaseModel):
    description: str = Field(min_length=2, max_length=200)
    amount: float = Field(gt=0)
    date: dt.date = Field(default_factory=dt.date.today)


class Correction(BaseModel):
    category: Category


@app.post("/expenses")
def add_expense(expense: Expense):
    clf = model.train(storage.load())
    category, confidence = model.predict(clf, expense.description)
    row = storage.add({
        "date": expense.date.isoformat(),
        "description": expense.description.strip(),
        "amount": expense.amount,
        "category": category,
        "corrected": False,
    })
    return {**row, "confidence": confidence}


@app.get("/expenses")
def history():
    return storage.load().to_dict(orient="records")


@app.patch("/expenses/{expense_id}")
def correct(expense_id: int, body: Correction):
    if not storage.update_category(expense_id, body.category):
        raise HTTPException(404, "Expense not found")
    return {"ok": True}


@app.delete("/expenses/{expense_id}")
def remove(expense_id: int):
    if not storage.delete(expense_id):
        raise HTTPException(404, "Expense not found")
    return {"ok": True}
