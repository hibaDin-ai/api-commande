from datetime import datetime
from typing import Any

from backend.database import (
    ErreurMetier,
    collection_commandes,
    collection_historique,
    formater_iso,
)


def ajouter_evenement(
    commande_id: Any,
    numero_commande: str,
    client_identifiant: str,
    statut: str,
    date: datetime | None = None,
) -> None:
    collection_historique().insert_one({
        "commande_id": commande_id,
        "numero_commande": numero_commande,
        "client_identifiant": client_identifiant,
        "statut": statut,
        "date": date or datetime.now(),
    })


def grouper_evenements_par_commande(identifiants: list[Any]) -> dict[Any, list[dict[str, Any]]]:
    if not identifiants:
        return {}
    evenements = collection_historique().find({"commande_id": {"$in": identifiants}}).sort("date", 1)
    groupes: dict[Any, list[dict[str, Any]]] = {}
    for evenement in evenements:
        groupes.setdefault(evenement["commande_id"], []).append(evenement)
    return groupes


def historique_commande(utilisateur: dict[str, Any], numero: str) -> list[dict[str, str]]:
    commande = collection_commandes().find_one({"numero": numero})
    if not commande:
        raise ErreurMetier("Commande introuvable.", 404)
    if utilisateur["role"] != "admin" and commande["client_identifiant"] != utilisateur["identifiant"]:
        raise ErreurMetier("Accès refusé à cette commande.", 403)
    evenements = collection_historique().find({"commande_id": commande["_id"]}).sort("date", 1)
    return [
        {
            "numero_commande": evenement["numero_commande"],
            "statut": evenement["statut"],
            "date": formater_iso(evenement["date"]),
        }
        for evenement in evenements
    ]


def lister_historique(utilisateur: dict[str, Any]) -> list[dict[str, str]]:
    if utilisateur["role"] != "admin":
        raise ErreurMetier("Réservé à l'administrateur.", 403)
    evenements = collection_historique().find().sort("date", -1)
    return [
        {
            "date": formater_iso(evenement["date"]),
            "numero_commande": evenement["numero_commande"],
            "client_identifiant": evenement["client_identifiant"],
            "statut": evenement["statut"],
        }
        for evenement in evenements
    ]
