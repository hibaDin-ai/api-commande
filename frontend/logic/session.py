import sys
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

API = "http://127.0.0.1:8000"
ETATS = ["En attente", "En préparation", "Expédiée", "Livrée"]


def message_api(reponse):
    try:
        detail = reponse.json().get("detail", "Opération refusée.")
    except ValueError:
        return "Réponse invalide de l'API."
    if isinstance(detail, list):
        return "Vérifiez les informations saisies."
    return detail


def rediriger_selon_role():
    if st.session_state.get("jeton") and st.session_state.get("role") == "admin":
        st.switch_page("pages/logistique.py")
    elif st.session_state.get("jeton") and st.session_state.get("role") == "client":
        st.switch_page("pages/client.py")


def exiger_role(role):
    if st.session_state.get("role") != role or not st.session_state.get("jeton"):
        st.switch_page("app.py")
        st.stop()


def entetes():
    return {"Authorization": f"Bearer {st.session_state['jeton']}"}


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
