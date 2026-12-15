from typing import Literal

from pydantic import BaseModel, Field

RoleUtilisateur = Literal["client", "admin"]


class Inscription(BaseModel):
    identifiant: str = Field(min_length=1, description="Identifiant unique du client")
    email: str = Field(min_length=3, description="Adresse e-mail unique du client")
    mot_de_passe: str = Field(min_length=1, description="Mot de passe en clair à hacher")


class Connexion(BaseModel):
    identifiant: str = Field(min_length=1)
    mot_de_passe: str = Field(min_length=1)


class ClientReponse(BaseModel):
    identifiant: str
    email: str
    role: RoleUtilisateur


class ConnexionReponse(BaseModel):
    identifiant: str
    role: RoleUtilisateur
    jeton: str


class MessageReponse(BaseModel):
    message: str
