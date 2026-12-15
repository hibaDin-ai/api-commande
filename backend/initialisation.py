from datetime import datetime, timedelta
from typing import Any

from pymongo.database import Database

from backend.database import base
from backend.model.historique import STATUTS
from backend.securite import hasher_mot_de_passe

ARTICLES_INITIAUX: list[dict[str, Any]] = [
    {"reference": "ART-001", "nom": "Casque Bluetooth", "prix": 199},
    {"reference": "ART-002", "nom": "Clavier sans fil", "prix": 149},
    {"reference": "ART-003", "nom": "Souris sans fil", "prix": 89},
    {"reference": "ART-004", "nom": "Sac à dos", "prix": 249},
    {"reference": "ART-005", "nom": "Chargeur USB", "prix": 79},
]


def _creer_index(donnees: Database[dict[str, Any]]) -> None:
    donnees.clients.create_index("identifiant", unique=True)
    donnees.clients.create_index("email", unique=True)
    donnees.clients.create_index("jeton")
    donnees.article.create_index("reference", unique=True)
    donnees.article.create_index("nom", unique=True)
    donnees.commande.create_index("numero", unique=True)
    donnees.commande.create_index("client_identifiant")
    donnees.commande.create_index("statut")
    donnees.commande.create_index("date_creation")
    donnees.historique.create_index("commande_id")
    donnees.historique.create_index([("date", -1)])


def _inserer_jeu_de_demonstration(donnees: Database[dict[str, Any]]) -> None:
    empreinte = hasher_mot_de_passe("Client123")
    clients: list[dict[str, Any]] = []
    for i in range(1, 46):
        identifiant = f"Client-{i:03d}"
        existant = donnees.clients.find_one({"identifiant": identifiant})
        if existant:
            clients.append(existant)
            continue
        document: dict[str, Any] = {
            "identifiant": identifiant,
            "email": f"client{i:03d}@orango.local",
            "mot_de_passe": empreinte,
            "role": "client",
            "date_inscription": datetime.now() - timedelta(days=30),
        }
        document["_id"] = donnees.clients.insert_one(document).inserted_id
        clients.append(document)

    articles = list(donnees.article.find().sort("reference", 1))
    commandes: list[dict[str, Any]] = []
    groupes_evenements: list[list[dict[str, Any]]] = []
    maintenant = datetime.now()

    for i in range(1, 101):
        client = clients[(i - 1) % 45]
        date = maintenant - timedelta(days=1 + i % 15, hours=i % 8)
        etat = i % 4
        lignes = [
            {
                "reference": article["reference"],
                "nom": article["nom"],
                "prix": article["prix"],
            }
            for article in articles[: 1 + i % 5]
        ]
        numero = f"CMD-{i:03d}"
        commandes.append({
            "numero": numero,
            "client_id": client["_id"],
            "client_identifiant": client["identifiant"],
            "lignes": lignes,
            "total": sum(ligne["prix"] for ligne in lignes),
            "statut": STATUTS[etat],
            "date_creation": date,
        })
        groupes_evenements.append([
            {
                "numero_commande": numero,
                "client_identifiant": client["identifiant"],
                "statut": STATUTS[j],
                "date": date + timedelta(hours=j * 2),
            }
            for j in range(etat + 1)
        ])

    identifiants = donnees.commande.insert_many(commandes).inserted_ids
    historique: list[dict[str, Any]] = []
    for identifiant, groupe in zip(identifiants, groupes_evenements):
        for evenement in groupe:
            evenement["commande_id"] = identifiant
            historique.append(evenement)
    donnees.historique.insert_many(historique)


def initialiser() -> None:
    donnees = base()
    _creer_index(donnees)

    if donnees.article.count_documents({}) == 0:
        donnees.article.insert_many(ARTICLES_INITIAUX)

    if donnees.clients.find_one({"identifiant": "admin"}) is None:
        donnees.clients.insert_one({
            "identifiant": "admin",
            "email": "admin@orango.local",
            "mot_de_passe": hasher_mot_de_passe("Admin123"),
            "role": "admin",
            "date_inscription": datetime.now(),
        })

    if donnees.commande.count_documents({}) == 0:
        _inserer_jeu_de_demonstration(donnees)
