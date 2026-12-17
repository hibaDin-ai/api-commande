from logic.session import appeler, message_api


def charger_articles():
    reponse = appeler("GET", "/articles")
    if not reponse.ok:
        return None, message_api(reponse)
    return reponse.json(), None


def charger_commandes():
    reponse = appeler("GET", "/commandes")
    if not reponse.ok:
        return None, message_api(reponse)
    return reponse.json(), None


def commander(noms):
    reponse = appeler("POST", "/commandes", json={"articles": noms})
    if reponse.status_code == 201:
        return True, None
    return False, message_api(reponse)
