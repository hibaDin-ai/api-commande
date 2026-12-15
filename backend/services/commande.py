import re
from datetime import datetime
from typing import Any

from backend.database import ErreurMetier, collection_commandes, formater_iso
from backend.model.historique import STATUTS
from backend.services.article import trouver_article_par_nom
from backend.services.historique import (
    ajouter_evenement,
    grouper_evenements_par_commande,
)


def _serialiser_commande(
    document: dict[str, Any],
    evenements: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "numero": document["numero"],
        "client_identifiant": document["client_identifiant"],
        "lignes": document["lignes"],
        "total": document["total"],
        "statut": document["statut"],
        "date_creation": formater_iso(document["date_creation"]),
        "historique": [
            {"statut": evenement["statut"], "date": formater_iso(evenement["date"])}
            for evenement in evenements
        ],
    }


def _avec_historique(documents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not documents:
        return []
    groupes = grouper_evenements_par_commande([document["_id"] for document in documents])
    return [
        _serialiser_commande(document, groupes.get(document["_id"], []))
        for document in documents
    ]


def _prochain_numero() -> str:
    numero = collection_commandes().count_documents({}) + 1
    while collection_commandes().find_one({"numero": f"CMD-{numero:03d}"}):
        numero += 1
    return f"CMD-{numero:03d}"


def creer_commande(utilisateur: dict[str, Any], noms: list[str]) -> dict[str, Any]:
    if utilisateur["role"] != "client":
        raise ErreurMetier("Seul un client peut passer une commande.", 403)
    selection: list[str] = []
    for nom in noms:
        nom = nom.strip()
        if nom and nom not in selection:
            selection.append(nom)
    if not selection:
        raise ErreurMetier("Sélectionnez au moins un article.")

    lignes = [trouver_article_par_nom(nom) for nom in selection]
    numero = _prochain_numero()
    maintenant = datetime.now()
    document: dict[str, Any] = {
        "numero": numero,
        "client_id": utilisateur["_id"],
        "client_identifiant": utilisateur["identifiant"],
        "lignes": lignes,
        "total": sum(ligne["prix"] for ligne in lignes),
        "statut": STATUTS[0],
        "date_creation": maintenant,
    }
    resultat = collection_commandes().insert_one(document)
    ajouter_evenement(
        commande_id=resultat.inserted_id,
        numero_commande=numero,
        client_identifiant=utilisateur["identifiant"],
        statut=STATUTS[0],
        date=maintenant,
    )
    document["_id"] = resultat.inserted_id
    return _avec_historique([document])[0]


def lister_commandes(
    utilisateur: dict[str, Any],
    client: str = "",
    statut: str = "",
) -> list[dict[str, Any]]:
    filtre: dict[str, Any] = {}
    if utilisateur["role"] == "client":
        filtre["client_identifiant"] = utilisateur["identifiant"]
    else:
        if client and client.strip():
            filtre["client_identifiant"] = {
                "$regex": re.escape(client.strip()),
                "$options": "i",
            }
        if statut and statut != "Tous":
            if statut not in STATUTS:
                raise ErreurMetier("Statut inconnu.")
            filtre["statut"] = statut
    documents = list(collection_commandes().find(filtre).sort("date_creation", -1))
    return _avec_historique(documents)


def changer_statut(numero: str, statut: str) -> dict[str, Any]:
    if statut not in STATUTS:
        raise ErreurMetier("Statut inconnu.")
    commande = collection_commandes().find_one({"numero": numero})
    if not commande:
        raise ErreurMetier("Commande introuvable.", 404)
    actuel = commande["statut"]
    if STATUTS.index(actuel) >= len(STATUTS) - 1:
        raise ErreurMetier("Commande déjà livrée. Aucune transition possible.")
    attendu = STATUTS[STATUTS.index(actuel) + 1]
    if statut != attendu:
        raise ErreurMetier(
            f"Transition non autorisée : {actuel} → {statut}. Étape attendue : {attendu}."
        )
    resultat = collection_commandes().update_one(
        {"_id": commande["_id"], "statut": actuel},
        {"$set": {"statut": statut}},
    )
    if resultat.modified_count != 1:
        raise ErreurMetier("La commande a changé entre-temps. Relancez l'opération.", 409)
    ajouter_evenement(
        commande_id=commande["_id"],
        numero_commande=commande["numero"],
        client_identifiant=commande["client_identifiant"],
        statut=statut,
    )
    commande["statut"] = statut
    return _avec_historique([commande])[0]
