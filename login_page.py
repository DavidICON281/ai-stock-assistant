"""Welcome page of the AI Stock Assistant: log in or create an account."""

import streamlit as st

from auth import log_in, register

# Page style for the welcome page only
LOGIN_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
header[data-testid="stHeader"], #MainMenu, footer { display: none; }
.block-container { padding-top: 2.5rem; max-width: 1180px; }

/* Left side: the green brand panel */
.brand { background: linear-gradient(150deg, #173F31 0%, #2E7D5B 70%, #4E9A73 100%);
         border-radius: 28px; padding: 38px 40px; color: white; min-height: 600px;
         position: relative; overflow: hidden; }
.brand::after { content: ""; position: absolute; width: 320px; height: 320px; border-radius: 50%;
                background: rgba(217, 164, 65, .22); right: -110px; bottom: -120px; }
.logo { display: flex; align-items: center; gap: 12px; font-weight: 800; font-size: 1.15rem; }
.logo .mark { width: 42px; height: 42px; border-radius: 12px; background: #D9A441;
              display: flex; align-items: center; justify-content: center; font-size: 1.3rem; }
.brand h1 { color: white; font-size: 2.3rem; font-weight: 800; line-height: 1.15; margin: 34px 0 10px; }
.brand .lead { opacity: .85; font-size: 1rem; margin-bottom: 26px; }

/* The chat preview */
.chat { background: rgba(255, 255, 255, .10); border: 1px solid rgba(255, 255, 255, .18);
        border-radius: 20px; padding: 18px; position: relative; z-index: 1; }
.chat .top { display: flex; align-items: center; gap: 10px; font-weight: 600; font-size: .9rem;
             margin-bottom: 14px; }
.chat .dot { width: 9px; height: 9px; border-radius: 50%; background: #7CE0A3; }
.row { display: flex; gap: 10px; margin-bottom: 10px; align-items: flex-end; }
.row.me { justify-content: flex-end; }
.avatar { width: 32px; height: 32px; border-radius: 50%; background: #D9A441; flex-shrink: 0;
          display: flex; align-items: center; justify-content: center; font-size: 1rem; }
.bubble { padding: 10px 14px; border-radius: 16px; font-size: .88rem; line-height: 1.4; max-width: 80%; }
.me .bubble { background: white; color: #1E2A25; border-bottom-right-radius: 4px; }
.ai .bubble { background: rgba(255, 255, 255, .16); border-bottom-left-radius: 4px; }

/* Small feature chips */
.chips { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 22px; position: relative; z-index: 1; }
.chip { background: rgba(255, 255, 255, .12); border-radius: 999px; padding: 7px 14px; font-size: .82rem; }

/* Right side: the form */
.welcome h2 { font-size: 1.9rem; font-weight: 800; color: #1E2A25; margin: 40px 0 4px; }
.welcome p { color: #6B7A72; margin-bottom: 18px; }
[data-testid="stForm"] { border: none; padding: 0; }
.stTextInput input { border-radius: 12px; padding: 12px 14px; }
.stButton button, [data-testid="stFormSubmitButton"] button { border-radius: 12px; padding: 12px; font-weight: 700; }
.small { color: #8A958F; font-size: .8rem; text-align: center; margin-top: 18px; }
</style>
"""

BRAND_PANEL = """
<div class="brand">
  <div class="logo"><div class="mark">🛒</div>AI Stock Assistant</div>
  <h1>Never run out.<br>Never over-order.</h1>
  <div class="lead">AI that predicts what your shop will sell, and tells you exactly what to buy.</div>
  <div class="chat">
    <div class="top"><span class="dot"></span>AI assistant · online</div>
    <div class="row me"><div class="bubble">Why should I buy 158 milk?</div></div>
    <div class="row ai"><div class="avatar">🤖</div>
      <div class="bubble">You have 120 on the shelf, but you'll sell about 252 this week.
      You'd run out on Tuesday, so 158 keeps the shelf full. 🥛</div></div>
    <div class="row me"><div class="bubble">Which day is busiest?</div></div>
    <div class="row ai"><div class="avatar">🤖</div>
      <div class="bubble">Wednesday (45). Sunday is the quietest (14).</div></div>
  </div>
  <div class="chips">
    <span class="chip">🔮 Daily sales forecasts</span>
    <span class="chip">🛒 3 / 7 / 30-day orders</span>
    <span class="chip">📧 Email alerts</span>
  </div>
</div>
"""


def show_login_page():
    """Two-sided welcome page: brand and chat preview on the left, the form on the right."""
    st.markdown(LOGIN_STYLE, unsafe_allow_html=True)
    left, right = st.columns([1.15, 1], gap="large")

    with left:
        st.markdown(BRAND_PANEL, unsafe_allow_html=True)

    with right:
        st.markdown('<div class="welcome"><h2>Welcome 👋</h2>'
                    '<p>Log in to see your shop, or create a free account.</p></div>',
                    unsafe_allow_html=True)
        login_tab, register_tab = st.tabs(["🔑 Log in", "📝 Create account"])

        with login_tab:
            with st.form("login_form"):
                email = st.text_input("Email", placeholder="you@example.com", key="login_email")
                password = st.text_input("Password", type="password", placeholder="Your password",
                                         key="login_password")
                if st.form_submit_button("Log in", type="primary", width="stretch"):
                    ok, result = log_in(email, password)
                    if ok:
                        st.session_state["user"] = result
                        st.rerun()
                    else:
                        st.error(result)

        with register_tab:
            with st.form("register_form"):
                name = st.text_input("Your name", placeholder="David", key="register_name")
                email = st.text_input("Email", placeholder="you@example.com", key="register_email")
                password = st.text_input("Password", type="password", placeholder="At least 6 characters",
                                         key="register_password")
                if st.form_submit_button("Create account", type="primary", width="stretch"):
                    ok, message = register(name, email, password)
                    if ok:
                        st.success(message)
                    else:
                        st.error(message)

        st.markdown('<div class="small">🔒 Passwords are stored securely by Supabase.<br>'
                    'Demo shop data: Favorita store 1, 2017.</div>', unsafe_allow_html=True)