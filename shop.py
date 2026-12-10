"""Engine of the AI Stock Assistant: stock, predictions and orders for the demo shop."""

import joblib
import numpy as np
import pandas as pd

# Files and settings
MODEL_FILE = "models/demo_favorita_store1.joblib"
SHOP_FILE = "data/demo_shop_2017.csv"
CYCLE_DAYS = {"3_day": 3, "weekly": 7, "monthly": 30}
GROUP_NAMES = {3: "Next 3 days", 7: "Next 7 days", 30: "Next 30 days"}
SAFETY = 0.10


def load_model():
    """Open the saved model (preparation steps, clue list and the 3 models)."""
    return joblib.load(MODEL_FILE)


def load_shop():
    """Open the demo shop's 2017 data."""
    return pd.read_csv(SHOP_FILE, parse_dates=["date"])


def get_stock(shop, day, family):
    """How many of each product are on the shelf on the chosen day."""
    today = shop[(shop["date"] == day) & (shop["family"] == family)].copy()
    today["cover_days"] = today["order_cycle"].map(CYCLE_DAYS)
    today["in_stock"] = (today["avg_last_7_days"].fillna(0) * today["cover_days"] * 0.5).round().astype(int)
    return today[["item_nbr", "name", "price", "shelf_life_days", "cover_days", "in_stock"]]


def predict(model, shop, day, family):
    """The model predicts each product's sales for each of the next 7 days."""
    next_week = shop[(shop["date"] > day) & (shop["date"] <= day + pd.Timedelta(days=7))
                     & (shop["family"] == family)].copy()
    if next_week.empty:
        return next_week

    ready = model["prep"].transform(next_week[model["columns"]])
    guesses = [np.clip(model[name].predict(ready), 0, None) for name in ["lightgbm", "xgboost", "forest"]]
    next_week["predicted"] = np.mean(guesses, axis=0)
    next_week["day_number"] = (next_week["date"] - day).dt.days
    return next_week[["item_nbr", "date", "day_number", "predicted", "unit_sales"]]


def make_orders(model, shop, day, family):
    """How much of each product to buy, grouped by 3, 7 or 30 days."""
    day = pd.Timestamp(day)
    orders = get_stock(shop, day, family)
    daily = predict(model, shop, day, family)
    if orders.empty or daily.empty:
        return orders

    # Predicted sales for the next 3 days and the next 7 days
    next_3 = daily[daily["day_number"] <= 3].groupby("item_nbr")["predicted"].sum()
    next_7 = daily.groupby("item_nbr")["predicted"].sum()

    # Each product covers 3, 7 or 30 days, depending on how long it lasts
    sell_3 = orders["item_nbr"].map(next_3).fillna(0)
    sell_7 = orders["item_nbr"].map(next_7).fillna(0)
    orders["will_sell"] = np.select([orders["cover_days"] == 3, orders["cover_days"] == 7],
                                    [sell_3, sell_7], default=sell_7 * 30 / 7).round(1)

    # Order = expected sales + a small safety extra - what is on the shelf (never below 0)
    orders["to_buy"] = (orders["will_sell"] * (1 + SAFETY) - orders["in_stock"]).clip(lower=0).round().astype(int)
    orders["group"] = orders["cover_days"].map(GROUP_NAMES)
    return orders.sort_values(["cover_days", "to_buy"], ascending=[True, False])


# Quick test: run "python shop.py" in the terminal
if __name__ == "__main__":
    model = load_model()
    shop = load_shop()
    test = make_orders(model, shop, "2017-03-10", "DAIRY")
    print(test[["group", "name", "in_stock", "will_sell", "to_buy"]].head(15))