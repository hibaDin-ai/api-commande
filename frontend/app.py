import requests
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(page_title='OranGo | Gestion des commandes', page_icon='📦', layout='wide', initial_sidebar_state='collapsed')

def message_api(reponse):
    try:
        detail = reponse.json().get("detail", "Opération refusée.")
    except ValueError:
        return "Réponse invalide de l'API."
    if isinstance(detail, list):
        return "Vérifiez les informations saisies."
    return detail

if st.session_state.get("jeton") and st.session_state.get("role") == "admin":
    st.switch_page("pages/logistique.py")
elif st.session_state.get("jeton") and st.session_state.get("role") == "client":
    st.switch_page("pages/client.py")

st.markdown('''
<style>
.stApp {background:#f5f5f5;color:#252525;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stMainBlockContainer"] {max-width:1440px;padding:2.5rem 3vw 1rem;}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {display:none;}
.brand {display:flex;align-items:center;gap:12px;margin:0 0 18px;}
.brand-mark {background:#f28c28;color:white;border-radius:12px;width:44px;height:44px;display:grid;place-items:center;font-size:26px;font-weight:800;}
.brand-name {font-size:24px;font-weight:800;line-height:1.1;}
.brand-tagline {font-size:10px;letter-spacing:1.5px;color:#777;text-transform:uppercase;}
.intro {padding:24px; background:#fff7ef; border:1px solid #fce7d3; border-radius:22px; box-sizing:border-box;}
.eyebrow {color:#d66a13;font-size:11px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;}
.intro h1 {font-size:clamp(25px,3vw,38px);line-height:1.15;letter-spacing:-1px;color:#252525;padding:12px 0;}
.intro p {font-size:14px;color:#666;line-height:1.65;}
.feature {font-size:13px;color:#444;margin:12px 0;}
[data-testid="stForm"] {background:#fff;border:1px solid #eee;border-radius:10px;padding:22px 20px;box-shadow:0 5px 20px #00000008;}
[data-testid="stForm"] [data-testid="stVerticalBlock"] {gap:10px;}
.form-title {text-align:center;font-size:21px;font-weight:700;color:#252525;margin:0 0 8px;}
[data-testid="stTextInput"] input {font-size:13px;color:#252525;background:white;min-height:36px;}
[data-testid="stTextInput"] [data-baseweb="input"] {border:1px solid #e5e5e5;border-radius:5px;background:white;}
[data-testid="stTextInput"] button {color:#777;background:white;}
[data-testid="stTextInput"] input::placeholder {color:#999;}
[data-testid="stFormSubmitButton"] button {width:100%;min-height:39px;background:linear-gradient(100deg,#ff984f,#ff595f);color:white;border:0;border-radius:5px;font-weight:600;box-shadow:0 4px 9px #ff795433;}
[data-testid="stFormSubmitButton"] button:hover {background:linear-gradient(100deg,#f18738,#ef4854);color:white;}
.footer {text-align:center;color:#888;font-size:11px;margin-top:22px;}
@media(max-width:700px){[data-testid="stMainBlockContainer"]{padding:2rem 1rem 1rem;}.intro{padding:18px;}}
</style>
''', unsafe_allow_html=True)

st.markdown('''<div class="brand"><div class="brand-mark">O</div><div><div class="brand-name">OranGo</div><div class="brand-tagline">Order & Logistics</div></div></div>''', unsafe_allow_html=True)

presentation, connexion, inscription = st.columns([1.05, 1, 1], gap='medium')

with presentation:
    st.markdown('''<section class="intro"><div class="eyebrow">Bienvenue sur OranGo</div><h1>Vos commandes,<br>en toute simplicité.</h1><p>Une plateforme centralisée pour gérer vos commandes et suivre chaque étape, de la préparation jusqu’à la livraison.</p><div class="feature">📦 &nbsp; Gestion de vos commandes</div><div class="feature">🚚 &nbsp; Suivi des livraisons</div><div class="feature">🕒 &nbsp; Historique des événements</div></section>''', unsafe_allow_html=True)

with connexion:
    with st.form('login_form'):
        st.markdown('<div class="form-title">Connexion</div>', unsafe_allow_html=True)
        login_id = st.text_input('Identifiant', placeholder='Identifiant', label_visibility='collapsed', key='login_id')
        login_password = st.text_input('Mot de passe', placeholder='Mot de passe', type='password', label_visibility='collapsed', key='login_password')
        login_submit = st.form_submit_button('Se connecter', use_container_width=True)
        if login_submit:
            if not login_id.strip() or not login_password:
                st.warning('Veuillez remplir tous les champs.')
            else:
                try:
                    reponse = requests.post(
                        f"{API}/connexion",
                        json={"identifiant": login_id.strip(), "mot_de_passe": login_password},
                        timeout=10,
                    )
                except requests.RequestException:
                    st.error("API indisponible. Démarrez FastAPI, puis réessayez.")
                else:
                    if reponse.ok:
                        donnees = reponse.json()
                        st.session_state["jeton"] = donnees["jeton"]
                        st.session_state["identifiant"] = donnees["identifiant"]
                        st.session_state["role"] = donnees["role"]
                    else:
                        st.error(message_api(reponse))

with inscription:
    with st.form('register_form'):
        st.markdown('<div class="form-title">Créer un compte</div>', unsafe_allow_html=True)
        register_id = st.text_input('Identifiant', placeholder='Identifiant', label_visibility='collapsed', key='register_id')
        register_email = st.text_input('Adresse e-mail', placeholder='Adresse e-mail', label_visibility='collapsed', key='register_email')
        register_password = st.text_input('Mot de passe', placeholder='Mot de passe', type='password', label_visibility='collapsed', key='register_password')
        register_submit = st.form_submit_button("S’inscrire", use_container_width=True)
        if register_submit:
            if not register_id.strip() or not register_email.strip() or not register_password:
                st.warning('Veuillez remplir tous les champs.')
            elif '@' not in register_email or '.' not in register_email.split('@')[-1]:
                st.warning('Veuillez saisir une adresse e-mail valide.')
            else:
                try:
                    reponse = requests.post(
                        f"{API}/inscription",
                        json={
                            "identifiant": register_id.strip(),
                            "email": register_email.strip(),
                            "mot_de_passe": register_password,
                        },
                        timeout=10,
                    )
                except requests.RequestException:
                    st.error("API indisponible. Démarrez FastAPI, puis réessayez.")
                else:
                    if reponse.status_code == 201:
                        st.success("Compte créé. Connectez-vous avec votre identifiant.")
                    else:
                        st.error(message_api(reponse))

if st.session_state.get("jeton") and st.session_state.get("role") == "admin":
    st.switch_page("pages/logistique.py")
elif st.session_state.get("jeton") and st.session_state.get("role") == "client":
    st.switch_page("pages/client.py")

st.markdown('<div class="footer">© 2026 OranGo · Order & Logistics · Projet académique</div>', unsafe_allow_html=True)
