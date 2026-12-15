import hashlib
import secrets
from typing import Any

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.database import collection_clients

securite = HTTPBearer(auto_error=False)


def hasher_mot_de_passe(mot_de_passe: str) -> str:
    sel = secrets.token_bytes(16)
    empreinte = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel, 120_000)
    return f"pbkdf2_sha256$120000${sel.hex()}${empreinte.hex()}"


def verifier_mot_de_passe(mot_de_passe: str, stocke: str) -> bool:
    try:
        _, iterations, sel, empreinte = stocke.split("$")
        calcul = hashlib.pbkdf2_hmac(
            "sha256", mot_de_passe.encode(), bytes.fromhex(sel), int(iterations)
        ).hex()
    except (ValueError, AttributeError):
        return False
    return secrets.compare_digest(calcul, empreinte)


def generer_jeton() -> str:
    return secrets.token_urlsafe(32)


def utilisateur_courant(
    credentials: HTTPAuthorizationCredentials | None = Depends(securite),
) -> dict[str, Any]:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Connexion requise.")
    utilisateur = collection_clients().find_one({"jeton": credentials.credentials})
    if not utilisateur:
        raise HTTPException(status_code=401, detail="Session invalide.")
    return utilisateur


def administrateur(
    utilisateur: dict[str, Any] = Depends(utilisateur_courant),
) -> dict[str, Any]:
    if utilisateur["role"] != "admin":
        raise HTTPException(status_code=403, detail="Réservé à l'administrateur.")
    return utilisateur
