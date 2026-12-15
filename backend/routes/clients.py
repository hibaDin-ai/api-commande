from typing import Any

from fastapi import APIRouter, Depends

from backend.database import executer
from backend.model.client import (
    ClientReponse,
    Connexion,
    ConnexionReponse,
    Inscription,
    MessageReponse,
)
from backend.securite import utilisateur_courant
from backend.services.clients import connecter, deconnecter, inscrire

router = APIRouter(tags=["Clients"])


@router.post("/inscription", status_code=201, response_model=ClientReponse)
def route_inscription(donnees: Inscription) -> dict[str, str]:
    return executer(inscrire, donnees.identifiant, donnees.email, donnees.mot_de_passe)


@router.post("/connexion", response_model=ConnexionReponse)
def route_connexion(donnees: Connexion) -> dict[str, str]:
    return executer(connecter, donnees.identifiant, donnees.mot_de_passe)


@router.post("/deconnexion", response_model=MessageReponse)
def route_deconnexion(
    utilisateur: dict[str, Any] = Depends(utilisateur_courant),
) -> dict[str, str]:
    deconnecter(utilisateur)
    return {"message": "Déconnecté"}
