from typing import Any

from backend.database import ErreurMetier, collection_articles


def lister_articles() -> list[dict[str, Any]]:
    articles = collection_articles().find().sort("reference", 1)
    return [
        {
            "reference": article["reference"],
            "nom": article["nom"],
            "prix": article["prix"],
        }
        for article in articles
    ]


def trouver_article_par_nom(nom: str) -> dict[str, Any]:
    article = collection_articles().find_one({"nom": nom})
    if not article:
        raise ErreurMetier(f"Article inconnu : {nom}.")
    return {
        "reference": article["reference"],
        "nom": article["nom"],
        "prix": article["prix"],
    }
