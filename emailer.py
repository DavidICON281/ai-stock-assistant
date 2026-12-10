"""Email helper: sends the shopping list to the logged-in user through the Brevo API."""

import os

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
SENDER_EMAIL = os.getenv("GMAIL_ADDRESS")
BREVO_API_KEY = os.getenv("BREVO_API_KEY")
BREVO_URL = "https://api.brevo.com/v3/smtp/email"


def make_order_email(name, day, family, orders):
    """Build a tidy HTML email with the products to buy, grouped by order cycle."""
    to_buy = orders[orders["to_buy"] > 0].copy()
    to_buy["total"] = to_buy["to_buy"] * to_buy["price"]
    nice_day = pd.Timestamp(day).strftime("%A %d %B %Y")

    sections = ""
    for group, part in to_buy.groupby("group", sort=False):
        rows = "".join(
            f"<tr><td>{r['name']}</td><td align='right'>{r['to_buy']}</td>"
            f"<td align='right'>£{r['price']:.2f}</td><td align='right'>£{r['total']:,.2f}</td></tr>"
            for _, r in part.iterrows())
        sections += (f"<h3 style='color:#2E7D5B'>{group}</h3>"
                     "<table width='100%' cellpadding='6' style='border-collapse:collapse;font-size:14px'>"
                     "<tr style='background:#EDE8DC'><th align='left'>Product</th><th align='right'>Buy</th>"
                     "<th align='right'>Price</th><th align='right'>Total</th></tr>"
                     f"{rows}</table>")

    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:640px;margin:auto;color:#1E2A25">
      <div style="background:#2E7D5B;color:white;padding:22px;border-radius:14px">
        <h2 style="margin:0">🛒 Your shopping list</h2>
        <p style="margin:6px 0 0">{family.title()} · {nice_day}</p>
      </div>
      <p>Hi {name},</p>
      <p>Here is what the AI Stock Assistant recommends you order:
         <b>{len(to_buy)} products</b>, <b>{int(to_buy['to_buy'].sum()):,} items</b>,
         total <b>£{to_buy['total'].sum():,.2f}</b>.</p>
      {sections}
      <p style="color:#8A958F;font-size:12px">Forecasts from a machine learning model (demo data: Favorita store 1, 2017).</p>
    </div>"""
    subject = f"🛒 Your {family.title()} shopping list for {nice_day}"
    return subject, html


def send_email(to_address, subject, html):
    """Send an HTML email through Brevo's web API. Returns True/False and a message."""
    payload = {
        "sender": {"name": "AI Stock Assistant", "email": SENDER_EMAIL},
        "to": [{"email": to_address}],
        "subject": subject,
        "htmlContent": html,
        "textContent": "Your shopping list is in this email. Please open it in an email app that shows HTML.",
    }
    headers = {"api-key": BREVO_API_KEY, "accept": "application/json", "content-type": "application/json"}
    try:
        response = requests.post(BREVO_URL, json=payload, headers=headers, timeout=15)
        if response.status_code in (200, 201, 202):
            return True, f"📧 Sent to {to_address}"
        return False, f"Could not send the email: {response.status_code} {response.text}"
    except Exception as error:
        return False, f"Could not send the email: {error}"


# Quick test: run "python3 emailer.py" in the terminal
if __name__ == "__main__":
    from shop import load_model, load_shop, make_orders

    model, shop = load_model(), load_shop()
    day, family = pd.Timestamp("2017-03-10"), "DAIRY"
    orders = make_orders(model, shop, day, family)
    subject, html = make_order_email("David", day, family, orders)
    to_address = input("Send a test email to: ")
    print(send_email(to_address, subject, html))