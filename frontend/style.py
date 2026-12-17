import streamlit as st

STYLE_ACCUEIL = '''
<style>
.stApp {background:#f5f5f5;color:#252525;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stMainBlockContainer"] {max-width:1440px;padding:2.5rem 3vw 1rem;}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {display:none;}
.brand {display:flex;align-items:center;gap:12px;margin:0 0 18px;}
.brand-mark {background:#f28c28;color:white;border-radius:12px;width:44px;height:44px;display:grid;place-items:center;font-size:26px;font-weight:800;}
.brand-name {font-size:24px;font-weight:800;line-height:1.1;}
.brand-tagline {font-size:10px;letter-spacing:1.5px;color:#777;text-transform:uppercase;}
.intro {padding:24px; background:#fff7ef; border:1px solid #fce7d3; border-radius:22px; box-sizing:border-box;}
.eyebrow {color:#d66a13;font-size:11px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;}
.intro h1 {font-size:clamp(25px,3vw,38px);line-height:1.15;letter-spacing:-1px;color:#252525;padding:12px 0;}
.intro p {font-size:14px;color:#666;line-height:1.65;}
.feature {font-size:13px;color:#444;margin:12px 0;}
[data-testid="stForm"] {background:#fff;border:1px solid #eee;border-radius:10px;padding:22px 20px;box-shadow:0 5px 20px #00000008;}
[data-testid="stForm"] [data-testid="stVerticalBlock"] {gap:10px;}
.form-title {text-align:center;font-size:21px;font-weight:700;color:#252525;margin:0 0 8px;}
[data-testid="stTextInput"] input {font-size:13px;color:#252525;background:white;min-height:36px;}
[data-testid="stTextInput"] [data-baseweb="input"] {border:1px solid #e5e5e5;border-radius:5px;background:white;}
[data-testid="stTextInput"] button {color:#777;background:white;}
[data-testid="stTextInput"] input::placeholder {color:#999;}
[data-testid="stFormSubmitButton"] button {width:100%;min-height:39px;background:linear-gradient(100deg,#ff984f,#ff595f);color:white;border:0;border-radius:5px;font-weight:600;box-shadow:0 4px 9px #ff795433;}
[data-testid="stFormSubmitButton"] button:hover {background:linear-gradient(100deg,#f18738,#ef4854);color:white;}
.footer {text-align:center;color:#888;font-size:11px;margin-top:22px;}
@media(max-width:700px){[data-testid="stMainBlockContainer"]{padding:2rem 1rem 1rem;}.intro{padding:18px;}}
</style>
'''

STYLE_ESPACE = STYLE_ACCUEIL.replace(
    "[data-testid=\"stFormSubmitButton\"] button {",
    "[data-testid=\"stFormSubmitButton\"] button, [data-testid=\"stButton\"] button {",
).replace(
    "[data-testid=\"stFormSubmitButton\"] button:hover {",
    "[data-testid=\"stFormSubmitButton\"] button:hover, [data-testid=\"stButton\"] button:hover {",
) + '''
<style>
[data-testid="stVerticalBlockBorderWrapper"] {background:white;border-radius:10px;}
[data-testid="stCheckbox"] label {color:#252525;}
.order {border:1px solid #eee;border-radius:9px;padding:14px;margin:8px 0;background:white;color:#252525;}
.order-head {display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;font-weight:700;}
.order-meta {font-size:12px;color:#666;margin:8px 0;}
.steps {display:flex;justify-content:space-between;gap:4px;margin-top:14px;}
.step {flex:1;text-align:center;font-size:11px;color:#777; border-top:3px solid #ddd;padding-top:7px;}
.step.done {border-color:#f28c28;color:#b65a10;font-weight:600;}
.status {background:#fff0df;color:#a34d08;border-radius:5px;padding:3px 7px;font-size:12px;}
</style>
'''


def appliquer_style(espace=False):
    st.markdown(STYLE_ESPACE if espace else STYLE_ACCUEIL, unsafe_allow_html=True)


def marque():
    st.markdown(
        '<div class="brand"><div class="brand-mark">O</div><div>'
        '<div class="brand-name">OranGo</div>'
        '<div class="brand-tagline">Order & Logistics</div></div></div>',
        unsafe_allow_html=True,
    )


def pied():
    st.markdown(
        '<div class="footer">© 2026 OranGo · Order & Logistics · Projet académique</div>',
        unsafe_allow_html=True,
    )


def afficher_message(niveau, message):
    if not message:
        return
    if niveau == "succes":
        st.success(message)
    elif niveau == "avertissement":
        st.warning(message)
    else:
        st.error(message)
