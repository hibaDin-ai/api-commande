import streamlit as st

from logic.accueil import connecter, inscrire
from logic.session import rediriger_selon_role
from style import afficher_message, appliquer_style, marque, pied

st.set_page_config(page_title="OranGo | Gestion des commandes", page_icon="📦", layout="wide", initial_sidebar_state="collapsed")

rediriger_selon_role()
appliquer_style()
marque()

presentation, colonne_connexion, colonne_inscription = st.columns([1.05, 1, 1], gap="medium")
with presentation:
    st.markdown(
        '''<section class="intro"><div class="eyebrow">Bienvenue sur OranGo</div>'''
        '''<h1>Vos commandes,<br>en toute simplicité.</h1>'''
        '''<p>Une plateforme centralisée pour gérer vos commandes et suivre chaque étape, '''
        '''de la préparation jusqu’à la livraison.</p>'''
        '''<div class="feature">📦 &nbsp; Gestion de vos commandes</div>'''
        '''<div class="feature">🚚 &nbsp; Suivi des livraisons</div>'''
        '''<div class="feature">🕒 &nbsp; Historique des événements</div></section>''',
        unsafe_allow_html=True,
    )
with colonne_connexion:
    with st.form("login_form"):
        st.markdown('<div class="form-title">Connexion</div>', unsafe_allow_html=True)
        login_id = st.text_input("Identifiant", placeholder="Identifiant", label_visibility="collapsed", key="login_id")
        login_password = st.text_input(
            "Mot de passe", placeholder="Mot de passe", type="password", label_visibility="collapsed", key="login_password"
        )
        if st.form_submit_button("Se connecter", use_container_width=True):
            afficher_message(*connecter(login_id, login_password))
with colonne_inscription:
    with st.form("register_form"):
        st.markdown('<div class="form-title">Créer un compte</div>', unsafe_allow_html=True)
        register_id = st.text_input("Identifiant", placeholder="Identifiant", label_visibility="collapsed", key="register_id")
        register_email = st.text_input(
            "Adresse e-mail", placeholder="Adresse e-mail", label_visibility="collapsed", key="register_email"
        )
        register_password = st.text_input(
            "Mot de passe", placeholder="Mot de passe", type="password", label_visibility="collapsed", key="register_password"
        )
        if st.form_submit_button("S’inscrire", use_container_width=True):
            afficher_message(*inscrire(register_id, register_email, register_password))

rediriger_selon_role()
pied()
