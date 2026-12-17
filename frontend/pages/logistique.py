import streamlit as st

from logic.logistique import changer_statut, charger_activites, charger_commandes, filtrer, statistiques
from logic.session import ETATS, exiger_role, formater, quitter
from style import afficher_message, appliquer_style, marque, pied

st.set_page_config(page_title="OranGo | Logistique", page_icon="🚚", layout="wide", initial_sidebar_state="collapsed")

exiger_role("admin")
appliquer_style(espace=True)
marque()

st.markdown(
    '<section class="intro" style="padding:16px 24px"><div class="eyebrow">Espace logistique</div>'
    '<h1 style="font-size:27px;padding:4px 0;margin:0">Gestion logistique des commandes</h1>'
    '<p style="margin:0">Consultez, traitez et suivez les commandes de vos clients.</p></section>',
    unsafe_allow_html=True,
)
_, sortie = st.columns([8, 1.3])
with sortie:
    if st.button("Quitter", use_container_width=True):
        quitter()

commandes, erreur_commandes = charger_commandes()
if erreur_commandes:
    st.error(erreur_commandes)
    st.stop()
activites, erreur_activites = charger_activites()
if erreur_activites:
    st.error(erreur_activites)
    st.stop()

cle_statut = st.session_state.pop("statut_reset", None)
if cle_statut:
    st.session_state.pop(f"statut_{cle_statut}", None)

gauche, droite = st.columns([1.45, 1], gap="medium")
with gauche:
    with st.container(border=True):
        st.markdown('<div class="form-title">Liste des commandes</div>', unsafe_allow_html=True)
        a, b = st.columns(2)
        client = a.text_input("Recherche par client", placeholder="Client-001")
        numero = b.text_input("Numéro de commande", placeholder="CMD-001")
        filtre = st.selectbox("Statut", ["Tous"] + ETATS)
        resultats = filtrer(commandes, client, numero, filtre)
        st.caption(f"{len(resultats)} commande(s)")
        st.dataframe(
            [{
                "N° commande": commande["numero"],
                "Client": commande["client_identifiant"],
                "Date": formater(commande["date_creation"]),
                "Nb articles": len(commande["lignes"]),
                "Articles": ", ".join(ligne["nom"] for ligne in commande["lignes"]),
                "Statut": commande["statut"],
            } for commande in resultats],
            hide_index=True,
            use_container_width=True,
            height=245,
        )
        if resultats:
            identifiant = st.selectbox("Commande à traiter", [commande["numero"] for commande in resultats])
            commande = next(commande for commande in resultats if commande["numero"] == identifiant)
            try:
                etat = ETATS.index(commande["statut"])
            except ValueError:
                etat = 0
            dates = {evenement["statut"]: evenement["date"] for evenement in commande["historique"]}
            st.markdown(f"**{commande['numero']} — {commande['client_identifiant']}**")
            st.caption(
                "Création : "
                + formater(commande["date_creation"])
                + " | Articles : "
                + ", ".join(ligne["nom"] for ligne in commande["lignes"])
            )
            st.markdown("**Suivi chronologique**")
            for j, nom in enumerate(ETATS):
                if j <= etat:
                    st.markdown(f"🟠 **{nom}** — {formater(dates.get(nom))}")
                else:
                    st.caption(f"○ {nom} — À venir")
            st.caption("L'API n'accepte que l'étape suivante.")
            defaut = min(etat + 1, len(ETATS) - 1)
            statut_demande = st.selectbox("Statut demandé", ETATS, index=defaut, key=f"statut_{identifiant}")
            if st.button("Valider le statut", use_container_width=True):
                ok, message = changer_statut(identifiant, statut_demande)
                if ok:
                    st.session_state["statut_reset"] = identifiant
                    st.rerun()
                afficher_message("erreur", message)
        else:
            st.info("Aucune commande ne correspond à la recherche.")
with droite:
    chiffres = statistiques(commandes)
    with st.container(border=True):
        st.markdown('<div class="form-title">Statistiques</div>', unsafe_allow_html=True)
        a, b = st.columns(2)
        a.metric("Total commandes", chiffres["total"])
        b.metric("Clients distincts", chiffres["clients"])
        a.metric("En cours", chiffres["total"] - chiffres["comptes"][3])
        b.metric("Livrées", chiffres["comptes"][3])
        st.markdown("**Répartition par statut**")
        for etat, n in zip(ETATS, chiffres["comptes"]):
            st.progress(n / chiffres["total"] if chiffres["total"] else 0, text=f"{etat} : {n}")
        if chiffres["total"]:
            st.caption(f"Taux de livraison : {chiffres['comptes'][3] / chiffres['total']:.0%}")
        else:
            st.caption("Taux de livraison : 0 %")
    with st.container(border=True):
        st.markdown('<div class="form-title">Historique des activités</div>', unsafe_allow_html=True)
        st.dataframe(
            [{
                "Date": formater(activite["date"]),
                "Commande": activite["numero_commande"],
                "Client": activite["client_identifiant"],
                "Étape": activite["statut"],
            } for activite in activites],
            hide_index=True,
            use_container_width=True,
            height=280,
        )

pied()
