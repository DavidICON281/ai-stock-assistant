"""AI assistant: explains the shopping list in plain English using Claude."""

import os

import anthropic
import pandas as pd
from dotenv import load_dotenv

# Read the secret API key from the .env file
load_dotenv()
MODEL = "claude-haiku-5-5"
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Rules for the assistant
RULES = """You are a friendly stock assistant for a small independent shop.
Explain the shop's orders in plain, simple English, in 3 to 5 short sentences.
Only use the numbers in the fact sheet. Never invent numbers, products or reasons.
If the answer is not in the fact sheet, say you don't have that information.
The forecasts come from a machine learning model; you explain them, you do not change them.
How orders work: buy = expected sales for the product's order period + a 10% safety extra - stock on the shelf.
Fresh products are ordered for the next 3 days, weekly products for 7 days, long-life products for 30 days.
When it helps, point out the busiest and quietest days from the daily predictions."""


def make_fact_sheet(day, family, orders, daily, max_products=40):
    """Turn the shopping list and daily predictions into a short note for the assistant."""
    lines = [f"Day: {pd.Timestamp(day):%A %d %B %Y}. Product family: {family}.",
             "Each line: product | order period | in stock | will sell | buy | price each | predicted sales for the next 7 days"]

    for _, row in orders.sort_values("to_buy", ascending=False).head(max_products).iterrows():
        product_days = daily[daily["item_nbr"] == row["item_nbr"]].sort_values("date")
        per_day = ", ".join(f"{d:%a} {p:.0f}" for d, p in zip(product_days["date"], product_days["predicted"]))
        lines.append(f"{row['name']} | {row['group']} | {row['in_stock']} | {row['will_sell']:.0f} | "
                     f"{row['to_buy']} | £{row['price']:.2f} | {per_day}")

    lines.append(f"Total cost of the order: £{(orders['to_buy'] * orders['price']).sum():,.2f}")
    return "\n".join(lines)


def ask_assistant(question, fact_sheet, history=None):
    """Send the fact sheet and the question to Claude, and return its answer."""
    messages = list(history or [])
    messages.append({"role": "user", "content": f"Fact sheet:\n{fact_sheet}\n\nQuestion: {question}"})
    response = client.messages.create(model=MODEL, max_tokens=1500, system=RULES, messages=messages)

    # Keep only the answer text (skip Claude's thinking notes)
    return "".join(block.text for block in response.content if block.type == "text")


# Quick test: run "python3 assistant.py" in the terminal
if __name__ == "__main__":
    from shop import load_model, load_shop, make_orders, predict

    model, shop = load_model(), load_shop()
    day, family = pd.Timestamp("2017-03-10"), "DAIRY"
    orders = make_orders(model, shop, day, family)
    daily = predict(model, shop, day, family)
    note = make_fact_sheet(day, family, orders, daily)
    print(ask_assistant("Why should I buy so much semi-skimmed milk?", note))