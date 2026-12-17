from urllib.parse import quote

from logic.session import ETATS, appeler, message_api


def charger_commandes():
    reponse = appeler("GET", "/commandes")
    if not reponse.ok:
        return None, message_api(reponse)
    return reponse.json(), None


def charger_activites():
    reponse = appeler("GET", "/historique")
    if not reponse.ok:
        return None, message_api(reponse)
    return reponse.json(), None


def filtrer(commandes, client, numero, statut):
    client = client.strip().casefold()
    numero = numero.strip().casefold()
    return [
        commande for commande in commandes
        if client in commande["client_identifiant"].casefold()
        and numero in commande["numero"].casefold()
        and (statut == "Tous" or commande["statut"] == statut)
    ]


def changer_statut(numero, statut):
    reponse = appeler("PATCH", f"/commandes/{quote(numero)}/statut", json={"statut": statut})
    if reponse.ok:
        return True, None
    return False, message_api(reponse)


def statistiques(commandes):
    total = len(commandes)
    comptes = [sum(commande["statut"] == nom for commande in commandes) for nom in ETATS]
    clients = len({commande["client_identifiant"] for commande in commandes})
    return {"total": total, "comptes": comptes, "clients": clients}
