from pydantic import BaseModel


class ArticleReponse(BaseModel):
    reference: str
    nom: str
    prix: int
