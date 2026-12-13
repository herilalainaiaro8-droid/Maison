# Maison

Catalogue en ligne de pièces sélectionnées, développé avec Django : fiches produit, comptes
utilisateurs, gestion des annonces et messagerie entre acheteurs et vendeurs.

## Prérequis

- Python 3.12 ou plus récent

## Installation

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/>.

La base SQLite (`db.sqlite3`) n'est pas versionnée : elle est recréée par les migrations.
Crée un compte administrateur avec `python manage.py createsuperuser` si besoin.

## Configuration

| Variable | Valeur par défaut | Description |
|---|---|---|
| `DJANGO_SECRET_KEY` | clé de développement | Clé secrète à définir en production |
| `DJANGO_DEBUG` | `1` | Passer à `0` en production |
