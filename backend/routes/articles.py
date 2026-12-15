from typing import Any

from fastapi import APIRouter, Depends

from backend.model.article import ArticleReponse
from backend.securite import utilisateur_courant
from backend.services.article import lister_articles

router = APIRouter(tags=["Articles"])


@router.get("/articles", response_model=list[ArticleReponse])
def route_articles(
    _utilisateur: dict[str, Any] = Depends(utilisateur_courant),
) -> list[dict[str, Any]]:
    return lister_articles()
