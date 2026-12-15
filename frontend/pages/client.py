import streamlit as st
from datetime import datetime
from html import escape

import requests

API = "http://127.0.0.1:8000"
ETATS = ["En attente", "En préparation", "Expédiée", "Livrée"]

st.set_page_config(page_title="OranGo | Espace client", page_icon="📦", layout="wide", initial_sidebar_state="collapsed")

if st.session_state.get("role") != "client" or not st.session_state.get("jeton"):
    st.switch_page("app.py")
    st.stop()

def entetes():
    return {"Authorization": f"Bearer {st.session_state['jeton']}"}

def message_api(reponse):
    try:
        detail = reponse.json().get("detail", "Opération refusée.")
    except ValueError:
        return "Réponse invalide de l'API."
    if isinstance(detail, list):
        return "Vérifiez les informations saisies."
    return detail

def appeler(methode, chemin, **kwargs):
    try:
        reponse = requests.request(methode, f"{API}{chemin}", headers=entetes(), timeout=10, **kwargs)
    except requests.RequestException:
        st.error("API indisponible. Démarrez FastAPI.")
        st.stop()
    if reponse.status_code == 401:
        for cle in ("jeton", "identifiant", "role"):
            st.session_state.pop(cle, None)
        st.switch_page("app.py")
        st.stop()
    return reponse

def formater(valeur):
    if not valeur:
        return "Non renseignée"
    if isinstance(valeur, str):
        valeur = datetime.fromisoformat(valeur)
    return valeur.strftime("%d/%m/%Y %H:%M")

def quitter():
    try:
        requests.post(f"{API}/deconnexion", headers=entetes(), timeout=5)
    except requests.RequestException:
        pass
    for cle in ("jeton", "identifiant", "role"):
        st.session_state.pop(cle, None)
    st.switch_page("app.py")

st.markdown(r'''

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
[data-testid="stFormSubmitButton"] button, [data-testid="stButton"] button {width:100%;min-height:39px;background:linear-gradient(100deg,#ff984f,#ff595f);color:white;border:0;border-radius:5px;font-weight:600;box-shadow:0 4px 9px #ff795433;}
[data-testid="stFormSubmitButton"] button:hover, [data-testid="stButton"] button:hover {background:linear-gradient(100deg,#f18738,#ef4854);color:white;}
.footer {text-align:center;color:#888;font-size:11px;margin-top:22px;}
@media(max-width:700px){[data-testid="stMainBlockContainer"]{padding:2rem 1rem 1rem;}.intro{padding:18px;}}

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

''', unsafe_allow_html=True)

st.markdown('<div class="brand"><div class="brand-mark">O</div><div><div class="brand-name">OranGo</div><div class="brand-tagline">Order & Logistics</div></div></div>', unsafe_allow_html=True)

identifiant = escape(st.session_state["identifiant"])
st.markdown(f'''<section class="intro" style="padding:16px 24px"><div class="eyebrow">Espace client</div><h1 style="font-size:27px;padding:4px 0;margin:0">Vos commandes, en toute simplicité.</h1><p style="margin:0">Sélectionnez vos articles et suivez vos livraisons. Compte : {identifiant}</p></section>''', unsafe_allow_html=True)
_, sortie = st.columns([8, 1.3])
with sortie:
    if st.button("Quitter", use_container_width=True):
        quitter()

reponse_articles = appeler("GET", "/articles")
if not reponse_articles.ok:
    st.error(message_api(reponse_articles))
    st.stop()
articles = reponse_articles.json()

reponse_commandes = appeler("GET", "/commandes")
if not reponse_commandes.ok:
    st.error(message_api(reponse_commandes))
    st.stop()
commandes = reponse_commandes.json()

if st.session_state.pop("reset_selection", False):
    for i in range(len(articles)):
        st.session_state[f"article_{i}"] = False

gauche, droite = st.columns([1, 1.15], gap="medium")
with gauche:
    with st.container(border=True):
        st.markdown('<div class="form-title">Nos articles</div>', unsafe_allow_html=True)
        choix = []
        for i, article in enumerate(articles):
            a, b = st.columns([3, 1])
            with a:
                if st.checkbox(article["nom"], key=f"article_{i}"):
                    choix.append(article["nom"])
            with b:
                st.markdown(f"**{article['prix']} DH**")
        total = sum(article["prix"] for article in articles if article["nom"] in choix)
        st.markdown(f"**Total : {total} DH**")
        if st.button("Commander", disabled=not choix, use_container_width=True):
            reponse = appeler("POST", "/commandes", json={"articles": choix})
            if reponse.status_code == 201:
                st.session_state["order_notice"] = True
                st.session_state["reset_selection"] = True
                st.rerun()
            else:
                st.error(message_api(reponse))
        if st.session_state.pop("order_notice", False):
            st.success("Commande enregistrée.")

with droite:
    with st.container(border=True):
        st.markdown('<div class="form-title">Historique des commandes</div>', unsafe_allow_html=True)
        st.caption("Suivi chronologique de vos commandes")
        if not commandes:
            st.info("Aucune commande pour le moment.")
        for commande in commandes:
            try:
                etat = ETATS.index(commande["statut"])
            except ValueError:
                etat = 0
            noms = escape(", ".join(ligne["nom"] for ligne in commande["lignes"]))
            steps = "".join(
                f'<div class="step {"done" if i <= etat else ""}">{nom}</div>'
                for i, nom in enumerate(ETATS)
            )
            st.markdown(
                f'''<div class="order"><div class="order-head"><span>{escape(commande["numero"])}</span><span class="status">{escape(commande["statut"])}</span></div><div class="order-meta">{noms} · {commande["total"]} DH<br>{escape(formater(commande["date_creation"]))}</div><div class="steps">{steps}</div></div>''',
                unsafe_allow_html=True,
            )

st.markdown('<div class="footer">© 2026 OranGo · Order & Logistics · Projet académique</div>', unsafe_allow_html=True)
