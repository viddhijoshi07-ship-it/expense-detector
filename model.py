"""TF-IDF + Naive Bayes expense classifier."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

SEED = {
    "Food": "lunch at restaurant|dinner with family|pizza order|coffee at cafe|breakfast dosa|burger and fries|swiggy food delivery|zomato biryani|tea and samosa|ice cream|office canteen meal|sandwich and juice",
    "Travel": "uber ride to office|ola cab fare|bus ticket|train ticket to pune|flight booking|petrol for bike|diesel for car|metro card recharge|auto rickshaw fare|taxi to airport|hotel stay on trip|parking and toll charges",
    "Shopping": "bought new shoes|t shirt from mall|amazon order headphones|new jeans|flipkart mobile cover|bought a watch|dress for party|new laptop bag|furniture purchase|cosmetics and perfume|kitchen appliance|bought a gift",
    "Entertainment": "movie tickets|netflix subscription|spotify premium|concert pass|video game purchase|bowling with friends|amusement park entry|cricket match ticket|club night|comedy show|museum entry|gaming zone",
    "Bills": "electricity bill|water bill|wifi internet bill|mobile recharge|house rent|gas cylinder booking|insurance premium|credit card bill|loan emi|society maintenance|dth recharge|phone postpaid bill",
    "Groceries": "vegetables from market|milk and bread|rice and dal|monthly grocery shopping|fruits purchase|cooking oil|eggs and butter|bigbasket order|blinkit groceries|flour and sugar|spices and salt|supermarket household items",
}
CATEGORIES = list(SEED)


def train(history=None):
    """Train on seed examples plus categories the user corrected."""
    texts = [t for examples in SEED.values() for t in examples.split("|")]
    labels = [c for c, examples in SEED.items() for _ in examples.split("|")]
    if history is not None:
        fixed = history[history["corrected"]]
        texts += fixed["description"].tolist()
        labels += fixed["category"].tolist()
    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2)), MultinomialNB(alpha=0.3)
    )
    return model.fit(texts, labels)


def predict(model, description):
    """Return (category, confidence). Unknown words give 'Others'."""
    if model[0].transform([description]).nnz == 0:
        return "Others", 0.0
    probs = model.predict_proba([description])[0]
    best = probs.argmax()
    return str(model.classes_[best]), float(probs[best])
