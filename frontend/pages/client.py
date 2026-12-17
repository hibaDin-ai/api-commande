from html import escape

import streamlit as st

from logic.client import charger_articles, charger_commandes, commander
from logic.session import ETATS, exiger_role, formater, quitter
from style import afficher_message, appliquer_style, marque, pied

st.set_page_config(page_title="OranGo | Espace client", page_icon="📦", layout="wide", initial_sidebar_state="collapsed")

exiger_role("client")
appliquer_style(espace=True)
marque()

identifiant = escape(st.session_state["identifiant"])
st.markdown(
    f'''<section class="intro" style="padding:16px 24px"><div class="eyebrow">Espace client</div>'''
    f'''<h1 style="font-size:27px;padding:4px 0;margin:0">Vos commandes, en toute simplicité.</h1>'''
    f'''<p style="margin:0">Sélectionnez vos articles et suivez vos livraisons. Compte : {identifiant}</p></section>''',
    unsafe_allow_html=True,
)
_, sortie = st.columns([8, 1.3])
with sortie:
    if st.button("Quitter", use_container_width=True):
        quitter()

articles, erreur_articles = charger_articles()
if erreur_articles:
    st.error(erreur_articles)
    st.stop()
commandes, erreur_commandes = charger_commandes()
if erreur_commandes:
    st.error(erreur_commandes)
    st.stop()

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
            ok, message = commander(choix)
            if ok:
                st.session_state["order_notice"] = True
                st.session_state["reset_selection"] = True
                st.rerun()
            afficher_message("erreur", message)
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
                f'''<div class="order"><div class="order-head"><span>{escape(commande["numero"])}</span>'''
                f'''<span class="status">{escape(commande["statut"])}</span></div>'''
                f'''<div class="order-meta">{noms} · {commande["total"]} DH<br>{escape(formater(commande["date_creation"]))}</div>'''
                f'''<div class="steps">{steps}</div></div>''',
                unsafe_allow_html=True,
            )

pied()
