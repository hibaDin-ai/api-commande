import os
from datetime import datetime
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import HTTPException
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB: str = os.getenv("MONGO_DB", "api_commande")

_client: MongoClient[dict[str, Any]] | None = None


class ErreurMetier(Exception):
    def __init__(self, message: str, code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.code = code


def executer(action: Any, *args: Any, **kwargs: Any) -> Any:
    try:
        return action(*args, **kwargs)
    except ErreurMetier as exc:
        raise HTTPException(status_code=exc.code, detail=exc.message) from exc


def base() -> Database[dict[str, Any]]:
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        _client.admin.command("ping")
    return _client[MONGO_DB]


def collection_clients() -> Collection[dict[str, Any]]:
    return base().clients


def collection_articles() -> Collection[dict[str, Any]]:
    return base().article


def collection_commandes() -> Collection[dict[str, Any]]:
    return base().commande


def collection_historique() -> Collection[dict[str, Any]]:
    return base().historique


def formater_iso(valeur: datetime | str) -> str:
    if isinstance(valeur, datetime):
        return valeur.isoformat(timespec="seconds")
    return valeur
