# Expense Detector
An app that records expenses and predicts their category.

## Run
    pip install -r requirements.txt
    uvicorn api:app --reload        # terminal 1
    streamlit run app.py            # terminal 2
API docs: http://127.0.0.1:8000/docs

## How it works
Description -> TF-IDF -> Naive Bayes -> category -> expenses.csv -> dashboard.
Words the model has never seen are filed as "Others".
Categories you correct are used as training examples for later predictions.

## Limitations
- Small hand-written training set; add examples in model.py.
- CSV storage is meant for a single user.
