from typing import Any

from fastapi import APIRouter, Depends

from backend.database import executer
from backend.model.historique import (
    ActiviteHistoriqueReponse,
    HistoriqueCommandeReponse,
)
from backend.securite import administrateur, utilisateur_courant
from backend.services.historique import historique_commande, lister_historique

router = APIRouter(tags=["Historique"])


@router.get("/commandes/{numero}/historique", response_model=list[HistoriqueCommandeReponse])
def route_historique_commande(
    numero: str,
    utilisateur: dict[str, Any] = Depends(utilisateur_courant),
) -> list[dict[str, str]]:
    return executer(historique_commande, utilisateur, numero)


@router.get("/historique", response_model=list[ActiviteHistoriqueReponse])
def route_historique(
    utilisateur: dict[str, Any] = Depends(administrateur),
) -> list[dict[str, str]]:
    return executer(lister_historique, utilisateur)
