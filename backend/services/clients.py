from datetime import datetime
from typing import Any

from pymongo.errors import DuplicateKeyError

from backend.database import ErreurMetier, collection_clients
from backend.securite import (
    generer_jeton,
    hasher_mot_de_passe,
    verifier_mot_de_passe,
)


def inscrire(identifiant: str, email: str, mot_de_passe: str) -> dict[str, str]:
    identifiant = identifiant.strip()
    email = email.strip().lower()
    if not identifiant or not email or not mot_de_passe:
        raise ErreurMetier("Tous les champs sont obligatoires.")
    if "@" not in email or "." not in email.split("@")[-1]:
        raise ErreurMetier("Adresse e-mail invalide.")
    try:
        collection_clients().insert_one({
            "identifiant": identifiant,
            "email": email,
            "mot_de_passe": hasher_mot_de_passe(mot_de_passe),
            "role": "client",
            "date_inscription": datetime.now(),
        })
    except DuplicateKeyError as exc:
        raise ErreurMetier("Identifiant ou e-mail déjà utilisé.", 409) from exc
    return {"identifiant": identifiant, "email": email, "role": "client"}


def connecter(identifiant: str, mot_de_passe: str) -> dict[str, str]:
    utilisateur = collection_clients().find_one({"identifiant": identifiant.strip()})
    if not utilisateur or not verifier_mot_de_passe(mot_de_passe, utilisateur["mot_de_passe"]):
        raise ErreurMetier("Identifiant ou mot de passe incorrect.", 401)
    jeton = generer_jeton()
    collection_clients().update_one({"_id": utilisateur["_id"]}, {"$set": {"jeton": jeton}})
    return {
        "identifiant": utilisateur["identifiant"],
        "role": utilisateur["role"],
        "jeton": jeton,
    }


def deconnecter(utilisateur: dict[str, Any]) -> None:
    collection_clients().update_one({"_id": utilisateur["_id"]}, {"$unset": {"jeton": ""}})
