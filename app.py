"""AI Stock Assistant: demo app."""

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="AI Stock Assistant", page_icon="🛒", layout="wide")

from shop import load_model, load_shop, make_orders, predict
from assistant import ask_assistant, make_fact_sheet
from login_page import show_login_page
from emailer import make_order_email, send_email

# Only logged-in users can see the shop
if "user" not in st.session_state:
    show_login_page()
    st.stop()
user = st.session_state["user"]

# Page style: font, banner and cards
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu, footer { visibility: hidden; }
.hero { background: linear-gradient(120deg, #1F4D3D 0%, #2E7D5B 65%, #D9A441 140%);
        padding: 30px 36px; border-radius: 22px; color: white; margin-bottom: 20px; }
.hero h1 { margin: 0; font-size: 2.2rem; font-weight: 800; color: white; }
.hero p { margin: 6px 0 0; font-size: 1.05rem; opacity: .92; }
.card { background: white; border-radius: 18px; padding: 18px 20px; border: 1px solid #E6E0D2;
        box-shadow: 0 6px 20px rgba(31, 77, 61, .07); height: 100%; }
.card .label { font-size: .85rem; color: #6B7A72; }
.card .value { font-size: 1.9rem; font-weight: 800; color: #1F4D3D; line-height: 1.2; }
.card .note { font-size: .8rem; color: #8A958F; }
.cycle { border-radius: 18px; padding: 16px 18px; border: 1px solid #E6E0D2; height: 100%; }
.cycle .title { font-weight: 800; font-size: 1.05rem; }
.cycle .count { font-size: 1.7rem; font-weight: 800; }
.cycle .text { font-size: .85rem; opacity: .8; }
</style>
""", unsafe_allow_html=True)


def card(label, value, note=""):
    return f'<div class="card"><div class="label">{label}</div><div class="value">{value}</div><div class="note">{note}</div></div>'


def cycle_box(icon, title, count, text, colour):
    return (f'<div class="cycle" style="background:{colour}"><div class="title">{icon} {title}</div>'
            f'<div class="count">{count} products</div><div class="text">{text}</div></div>')


# Load the model and the shop once, then keep them in memory
@st.cache_resource
def get_model():
    return load_model()


@st.cache_data
def get_shop():
    return load_shop()


@st.cache_data
def get_daily(day, family):
    return predict(model, shop, pd.Timestamp(day), family)


model = get_model()
shop = get_shop()

# Sidebar: the user's choices
with st.sidebar:
    st.markdown("## 🛒 Stock Assistant")
    st.caption("AI ordering for small shops")
    st.markdown(f"👋 Hello, **{user['name']}**")
    if st.button("🚪 Log out", width="stretch"):
        st.session_state.clear()
        st.rerun()
    st.divider()
    first_day = shop["date"].min().date()
    last_day = (shop["date"].max() - pd.Timedelta(days=7)).date()
    day = st.date_input("📅 Day in the shop", value=pd.Timestamp("2017-03-10").date(),
                        min_value=first_day, max_value=last_day)
    family = st.selectbox("🏷️ Product family", sorted(shop["family"].unique()),
                          index=sorted(shop["family"].unique()).index("DAIRY"))
    if st.button("🔮 Show my orders", type="primary", width="stretch"):
        st.session_state["orders"] = make_orders(model, shop, day, family)
        st.session_state["choice"] = (day, family)
    st.divider()
    st.markdown("**How it works**")
    st.markdown("① Pick a day and an aisle  \n② The AI predicts the next days  \n③ You get your shopping list  \n④ Ask the AI why")

# Banner
nice_day = pd.Timestamp(day).strftime("%A %d %B %Y")
st.markdown(f'<div class="hero"><h1>Your shop on {nice_day}</h1>'
            f'<p>🏷️ {family.title()} · AI forecasts for the days ahead, turned into a shopping list</p></div>',
            unsafe_allow_html=True)

if "orders" not in st.session_state or st.session_state["choice"] != (day, family):
    st.info("👈 Pick a day and a product family, then click **Show my orders**.")
    st.stop()

orders = st.session_state["orders"]
if orders.empty:
    st.warning("No products to show for this day and family.")
    st.stop()

# Four summary cards
to_order = orders[orders["to_buy"] > 0]
cost = (orders["to_buy"] * orders["price"]).sum()
c1, c2, c3, c4 = st.columns(4)
c1.markdown(card("Products in this aisle", len(orders)), unsafe_allow_html=True)
c2.markdown(card("Need ordering", len(to_order), "the rest have enough stock"), unsafe_allow_html=True)
c3.markdown(card("Items to buy", f"{int(orders['to_buy'].sum()):,}"), unsafe_allow_html=True)
c4.markdown(card("Order cost", f"£{cost:,.2f}", "at catalogue prices"), unsafe_allow_html=True)
st.write("")

# The order cycle: how often each kind of product is ordered
counts = orders["group"].value_counts()
k1, k2, k3 = st.columns(3)
k1.markdown(cycle_box("🍞", "Every 3 days", counts.get("Next 3 days", 0), "Fresh food that goes off fast", "#FFF1E0"), unsafe_allow_html=True)
k2.markdown(cycle_box("📦", "Every week", counts.get("Next 7 days", 0), "Lasts up to two months", "#E8F3EC"), unsafe_allow_html=True)
k3.markdown(cycle_box("🥫", "Every month", counts.get("Next 30 days", 0), "Long-life products", "#EAF0F7"), unsafe_allow_html=True)
st.write("")

# Email the shopping list to the logged-in user
if st.button(f"📧 Email me this list ({user['email']})", type="primary"):
    with st.spinner("Sending..."):
        subject, html = make_order_email(user["name"], day, family, orders)
        ok, message = send_email(user["email"], subject, html)
    if ok:
        st.success(message)
    else:
        st.error(message)
st.write("")

# One tab per order cycle
tab_names = {"Next 3 days": "🍞 Next 3 days", "Next 7 days": "📦 Next 7 days", "Next 30 days": "🥫 Next 30 days"}
groups = [g for g in tab_names if g in counts.index]
for tab, group in zip(st.tabs([tab_names[g] for g in groups]), groups):
    with tab:
        part = orders[orders["group"] == group].copy()
        part["shelf_cover"] = (part["in_stock"] / part["will_sell"].replace(0, 1) * 100).clip(upper=100)
        part["total"] = part["to_buy"] * part["price"]
        left, right = st.columns([3, 2])
        with left:
            st.dataframe(
                part[["name", "in_stock", "will_sell", "shelf_cover", "to_buy", "price", "total"]],
                hide_index=True, width="stretch", height=420,
                column_config={
                    "name": "Product",
                    "in_stock": st.column_config.NumberColumn("In stock"),
                    "will_sell": st.column_config.NumberColumn("Will sell", format="%.0f"),
                    "shelf_cover": st.column_config.ProgressColumn("Shelf cover", min_value=0, max_value=100, format="%d%%"),
                    "to_buy": st.column_config.NumberColumn("Buy"),
                    "price": st.column_config.NumberColumn("Price (each)", format="£%.2f"),
                    "total": st.column_config.NumberColumn("Total", format="£%.2f"),
                })
        with right:
            top = part.nlargest(10, "to_buy")
            chart = alt.Chart(top).mark_bar(cornerRadiusEnd=6, color="#2E7D5B").encode(
                x=alt.X("to_buy:Q", title="Items to buy"),
                y=alt.Y("name:N", sort="-x", title=None),
                tooltip=["name", "in_stock", "to_buy", alt.Tooltip("total:Q", format=",.2f", title="Total (£)")])
            st.markdown("**Top 10 to buy**")
            st.altair_chart(chart, width="stretch")

# One product in detail
st.subheader("🔍 Look at one product")
product = st.selectbox("Product", orders["name"].tolist())
row = orders[orders["name"] == product].iloc[0]
daily = get_daily(day, family)
product_daily = daily[daily["item_nbr"] == row["item_nbr"]].sort_values("date").copy()
product_daily["day"] = product_daily["date"].dt.strftime("%a %d %b")
product_daily["left_on_shelf"] = (row["in_stock"] - product_daily["predicted"].cumsum()).clip(lower=0)

p1, p2 = st.columns([3, 2])
with p1:
    bars = alt.Chart(product_daily).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, color="#2E7D5B").encode(
        x=alt.X("day:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("predicted:Q", title="Predicted sales per day"),
        tooltip=["day", alt.Tooltip("predicted:Q", format=".1f", title="Predicted sales")])
    line = alt.Chart(product_daily).mark_line(point=True, color="#D9A441", strokeWidth=3).encode(
        x=alt.X("day:N", sort=None),
        y=alt.Y("left_on_shelf:Q", title="Left on the shelf"),
        tooltip=["day", alt.Tooltip("left_on_shelf:Q", format=".0f", title="Left on shelf")])
    st.altair_chart(alt.layer(bars, line).resolve_scale(y="independent"), width="stretch")
    st.caption("🟩 Predicted sales each day (left scale) · 🟧 What would be left on the shelf without a new order (right scale)")
with p2:
    runs_out = product_daily[product_daily["left_on_shelf"] <= 0]
    st.markdown(card("In stock now", int(row["in_stock"])), unsafe_allow_html=True)
    st.write("")
    st.markdown(card(f"Will sell ({row['group'].lower()})", f"{row['will_sell']:.0f}"), unsafe_allow_html=True)
    st.write("")
    st.markdown(card("Cost of this order", f"£{row['to_buy'] * row['price']:,.2f}",
                     f"{row['to_buy']} × £{row['price']:.2f} each"), unsafe_allow_html=True)
    st.write("")
    if row["to_buy"] == 0:
        st.success(f"✅ You have enough for the {row['group'].lower()}. No need to order.")
    elif runs_out.empty:
        st.info(f"📦 Your {int(row['in_stock'])} will last this week, but you'll need about "
                f"{row['will_sell']:.0f} for the {row['group'].lower()}. **Buy {row['to_buy']}.**")
    else:
        st.warning(f"⚠️ Runs out on **{runs_out.iloc[0]['day']}**. **Buy {row['to_buy']}** "
                   f"to cover the {row['group'].lower()}.")

# AI assistant chat
st.subheader("💬 Ask the AI assistant")
st.caption("Ask about this shopping list, for example: \"Why should I buy so much milk?\"")

# Each person in the chat has their own icon
AVATARS = {"user": "🧑‍💼", "assistant": "🤖"}

# Start a new chat when the day or family changes
if st.session_state.get("chat_choice") != (day, family):
    st.session_state["chat"] = []
    st.session_state["chat_choice"] = (day, family)

# Show the conversation so far
for message in st.session_state["chat"]:
    with st.chat_message(message["role"], avatar=AVATARS[message["role"]]):
        st.markdown(message["content"])

# Ask a new question
question = st.chat_input("Ask about your orders...")
if question:
    with st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(question)
    note = make_fact_sheet(day, family, orders, daily)
    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        with st.spinner("Thinking..."):
            answer = ask_assistant(question, note, st.session_state["chat"])
        st.markdown(answer)
    st.session_state["chat"] += [{"role": "user", "content": question},
                                 {"role": "assistant", "content": answer}]