# 🛒 AI Stock Assistant

**AI ordering for small shops: predict what will sell, order the right amount, waste less.**

🔗 **Live demo:** https://ai-stock-assistant-small-shops.streamlit.app

Small shop owners often guess what to order. Order too little and the shelf is empty; order too much and fresh food is thrown away. This app predicts daily sales for every product, turns the forecast into a shopping list, and lets the owner ask an AI assistant why.

## ✨ Features
- 🔮 **Daily sales forecasts** for every product in an aisle (machine learning ensemble)
- 🛒 **Order engine** that groups products by how long they last: every 3 days (fresh), every week, or every month (long-life)
- 📊 **Interactive dashboard**: shelf cover, top items to buy, a 7-day chart and "runs out on" alerts
- 💬 **AI assistant (Claude)** that explains the shopping list in plain English, using only the app's numbers
- 🔐 **Register / log in** with email confirmation (Supabase)
- 📧 **"Email me this list"** sends the shopping list to the logged-in user (Brevo)

## 🧠 How it works
1. **Data:** Corporación Favorita (Kaggle), store 1, 2013–2017, about 3,500 products. The catalogue (product names, prices, shelf life) was created for the demo.
2. **Features:** day of week, month, promotions, holidays, earthquake week, last week's sales, 7- and 28-day averages, product and family.
3. **Model:** an ensemble (average) of **LightGBM**, **XGBoost** and **Random Forest**, with a scikit-learn preprocessing pipeline fitted on training data only.
4. **Validation:** time-based split. Train 2013–2015, validate 2016, test on **2017**, which the model never saw. 2017 is also the demo shop.
5. **Order engine:** `to buy = predicted sales × 1.10 safety − stock on the shelf`
6. **LLM:** the app builds a fact sheet from the forecasts and sends it with the owner's question to Claude, which is told to explain only those numbers.

## 📈 Results (test set, 2017)
| Model | WAPE (lower is better) |
|---|---|
| Baseline (7-day average) | 68.0% |
| **Ensemble** | **61.3%** (about 10% better) |
| Ensemble, fresh products only | 48.2% vs 56.0% baseline (about 14% better) |
| Ensemble, weekly totals | 33.8% vs 34.9% baseline |

## ⚠️ Limitations
- Daily sales per product are very noisy, so day-level errors stay high. Weekly totals are much more accurate.
- Stock levels are not in the dataset, so the demo **estimates** stock on the shelf from recent sales.
- Product names and prices are made up for the demo; a real shop would use its own catalogue.
- Days when a product was out of stock look like "zero sales", which can pull forecasts down.
- One store only; a real deployment would retrain on each shop's own data.

## 🛠️ Tech stack
Python · pandas · scikit-learn · LightGBM · XGBoost · Streamlit · Altair · Claude API (Anthropic) · Supabase · Brevo · Docker · Streamlit Community Cloud

## 📁 Files
| File | What it does |
|---|---|
| `01_sales_forecasting.ipynb` | Data cleaning, EDA, feature engineering, model training and evaluation |
| `shop.py` | Loads the model and demo shop, predicts sales and builds the orders |
| `assistant.py` | Fact sheet + Claude API for the AI assistant |
| `auth.py` · `login_page.py` | Register / log in with Supabase, and the welcome page |
| `emailer.py` | Builds and sends the shopping list email |
| `app.py` | The Streamlit dashboard |
| `Dockerfile` | Container recipe to run the app anywhere |

## 👤 Author
**David Ugbaja**, MSc Artificial Intelligence, University of Bedfordshire