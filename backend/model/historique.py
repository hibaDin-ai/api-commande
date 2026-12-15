from typing import Literal

from pydantic import BaseModel

StatutCommande = Literal["En attente", "En préparation", "Expédiée", "Livrée"]
STATUTS: tuple[StatutCommande, ...] = (
    "En attente",
    "En préparation",
    "Expédiée",
    "Livrée",
)


class EvenementCommande(BaseModel):
    statut: StatutCommande
    date: str


class HistoriqueCommandeReponse(BaseModel):
    numero_commande: str
    statut: StatutCommande
    date: str


class ActiviteHistoriqueReponse(BaseModel):
    date: str
    numero_commande: str
    client_identifiant: str
    statut: StatutCommande
