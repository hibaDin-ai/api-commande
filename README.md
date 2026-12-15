# OranGo — API de suivi des commandes

Application de suivi des commandes : interface Streamlit, API FastAPI, base MongoDB.

```
frontend/     pages Streamlit (accueil, client, logistique)
backend/      API FastAPI (model, services, routes)
```

## Prérequis

- Python 3.13
- MongoDB accessible sur `localhost:27017` (MongoDB Compass pour consulter les données)
- Docker, si MongoDB n’est pas installé comme service Windows

Le dépôt contient déjà un environnement virtuel `venv`.

## Installation

Depuis le dossier du projet :

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Le fichier `.env` à la racine indique la base utilisée :

```
MONGO_URI=mongodb://localhost:27017
MONGO_DB=api_commande
```

## Démarrer MongoDB

Si aucun serveur n’écoute sur le port 27017 :

```powershell
docker start orango-mongo
```

La première fois, créer le conteneur :

```powershell
docker run -d --name orango-mongo -p 27017:27017 -v orango-mongo-data:/data/db mongo:7
```

Dans Compass, se connecter à `mongodb://localhost:27017`, base `api_commande`. Collections : `clients`, `article`, `commande`, `historique`.

## Lancer l’API

Dans un terminal, à la racine du projet :

```powershell
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Au premier démarrage, l’API crée les index, le catalogue, le compte admin et 100 commandes fictives si la base est vide.

- API : http://127.0.0.1:8000
- Documentation Swagger : http://127.0.0.1:8000/docs

## Lancer l’interface

Dans un second terminal, à la racine du projet :

```powershell
.\venv\Scripts\python.exe -m streamlit run frontend/app.py
```

Interface : http://127.0.0.1:8501

L’API doit déjà tourner. Sans elle, la connexion affiche que FastAPI est indisponible.

## Comptes

| Rôle | Identifiant | Mot de passe | Page |
|---|---|---|---|
| Administrateur | `admin` | `Admin123` | Logistique |
| Client de démonstration | `Client-001` | `Client123` | Espace client |

Les clients `Client-002` à `Client-045` utilisent aussi le mot de passe `Client123`. L’inscription depuis l’accueil crée un compte `client` dans la collection `clients`. Le mot de passe y est stocké hashé.

Un client ne voit que ses commandes. Seul l’admin change un statut, et seulement vers l’étape suivante : En attente, En préparation, Expédiée, Livrée.
