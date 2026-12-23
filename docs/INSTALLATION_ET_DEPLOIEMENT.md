# Guide d'Installation et de Déploiement

## 1. Prérequis système

- Python `3.11+` (projet validé sous Python `3.13`)
- `pip` et module `venv`
- Dépendances listées dans `requirements.txt` (`Django==6.1.1`, `pillow==12.3.0`, `reportlab==5.0.1`, `asgiref==3.12.1`, `charset-normalizer==3.5.2`, `sqlparse==0.6.0`)

## 2. Installation locale (développement)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## 3. Initialisation optionnelle des données de référence

```bash
export BJM_SEED_ADMIN_PASSWORD="MotDePasseAdminRobuste"
export BJM_SEED_AGENT_PASSWORD="MotDePasseAgentRobuste"
python manage.py seed_parking_data
```

## 4. Configuration de production

1. Définir les variables d'environnement :
   - `DJANGO_DEBUG=False`
   - `DJANGO_SECRET_KEY=<clé aléatoire >= 50 caractères>`
   - `DJANGO_ALLOWED_HOSTS=parking.mairie-bujumbura.bi,127.0.0.1`
   - `DJANGO_SECURE_COOKIES=True`
2. Collecter les fichiers statiques :
   ```bash
   python manage.py collectstatic --noinput
   ```
3. Vérifier la configuration de déploiement :
   ```bash
   python manage.py check --deploy
   ```
4. Exécuter derrière un serveur WSGI (`gunicorn bujumbura_parking_project.wsgi:application`) et un reverse proxy HTTPS (Nginx) assurant la terminaison TLS, `SECURE_SSL_REDIRECT` et les en-têtes `HSTS`.
5. Planifier des sauvegardes régulières de la base de données avant toute mise à jour ou migration.
