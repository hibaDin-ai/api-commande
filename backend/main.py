import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI

RACINE = str(Path(__file__).resolve().parents[1])
if RACINE not in sys.path:
    sys.path.insert(0, RACINE)

from backend.initialisation import initialiser
from backend.routes import articles, clients, commandes, historique


@asynccontextmanager
async def duree_de_vie(_application: FastAPI) -> AsyncIterator[None]:
    try:
        initialiser()
    except Exception as exc:
        raise RuntimeError(
            "MongoDB est injoignable. Démarrez le serveur local, puis ouvrez la base api_commande dans Compass."
        ) from exc
    yield


app = FastAPI(
    title="API de suivi des commandes",
    description=(
        "Cycle de vie des commandes OranGo. "
        "Collections MongoDB : clients, article, commande, historique. "
        "Transitions autorisées : En attente → En préparation → Expédiée → Livrée."
    ),
    version="1.0.0",
    lifespan=duree_de_vie,
)

app.include_router(clients.router)
app.include_router(articles.router)
app.include_router(commandes.router)
app.include_router(historique.router)


@app.get("/", tags=["Accueil"])
def accueil() -> dict[str, Any]:
    return {
        "message": "Bienvenue dans l'API de suivi des commandes",
        "base": "api_commande",
        "collections": ["clients", "article", "commande", "historique"],
    }
