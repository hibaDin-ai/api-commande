import requests
import streamlit as st

from logic.session import API, message_api


def connecter(identifiant, mot_de_passe):
    identifiant = identifiant.strip()
    if not identifiant or not mot_de_passe:
        return "avertissement", "Veuillez remplir tous les champs."
    try:
        reponse = requests.post(
            f"{API}/connexion",
            json={"identifiant": identifiant, "mot_de_passe": mot_de_passe},
            timeout=10,
        )
    except requests.RequestException:
        return "erreur", "API indisponible. Démarrez FastAPI, puis réessayez."
    if not reponse.ok:
        return "erreur", message_api(reponse)
    donnees = reponse.json()
    st.session_state["jeton"] = donnees["jeton"]
    st.session_state["identifiant"] = donnees["identifiant"]
    st.session_state["role"] = donnees["role"]
    return None, None


def inscrire(identifiant, email, mot_de_passe):
    identifiant = identifiant.strip()
    email = email.strip()
    if not identifiant or not email or not mot_de_passe:
        return "avertissement", "Veuillez remplir tous les champs."
    if "@" not in email or "." not in email.split("@")[-1]:
        return "avertissement", "Veuillez saisir une adresse e-mail valide."
    try:
        reponse = requests.post(
            f"{API}/inscription",
            json={"identifiant": identifiant, "email": email, "mot_de_passe": mot_de_passe},
            timeout=10,
        )
    except requests.RequestException:
        return "erreur", "API indisponible. Démarrez FastAPI, puis réessayez."
    if reponse.status_code == 201:
        return "succes", "Compte créé. Connectez-vous avec votre identifiant."
    return "erreur", message_api(reponse)
