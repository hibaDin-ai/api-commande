from typing import Any

from fastapi import APIRouter, Depends, Query

from backend.database import executer
from backend.model.commande import (
    ChangementStatut,
    CommandeReponse,
    NouvelleCommande,
)
from backend.securite import administrateur, utilisateur_courant
from backend.services.commande import changer_statut, creer_commande, lister_commandes

router = APIRouter(tags=["Commandes"])


@router.post("/commandes", status_code=201, response_model=CommandeReponse)
def route_creation_commande(
    donnees: NouvelleCommande,
    utilisateur: dict[str, Any] = Depends(utilisateur_courant),
) -> dict[str, Any]:
    return executer(creer_commande, utilisateur, donnees.articles)


@router.get("/commandes", response_model=list[CommandeReponse])
def route_commandes(
    client: str = Query(default="", description="Filtre sur l'identifiant client"),
    statut: str = Query(default="", description="Statut exact, ou vide pour tous"),
    utilisateur: dict[str, Any] = Depends(utilisateur_courant),
) -> list[dict[str, Any]]:
    return executer(lister_commandes, utilisateur, client, statut)


@router.patch("/commandes/{numero}/statut", response_model=CommandeReponse)
def route_changement_statut(
    numero: str,
    donnees: ChangementStatut,
    _utilisateur: dict[str, Any] = Depends(administrateur),
) -> dict[str, Any]:
    return executer(changer_statut, numero, donnees.statut.strip())
