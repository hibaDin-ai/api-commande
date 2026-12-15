from pydantic import BaseModel, Field

from backend.model.historique import EvenementCommande, StatutCommande


class LigneCommande(BaseModel):
    reference: str
    nom: str
    prix: int


class NouvelleCommande(BaseModel):
    articles: list[str] = Field(min_length=1, description="Liste des noms d'articles choisis")


class ChangementStatut(BaseModel):
    statut: str = Field(
        min_length=1,
        description="Statut cible : En attente, En préparation, Expédiée ou Livrée",
    )


class CommandeReponse(BaseModel):
    numero: str
    client_identifiant: str
    lignes: list[LigneCommande]
    total: int
    statut: StatutCommande
    date_creation: str
    historique: list[EvenementCommande]
