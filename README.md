# Régie des Parkings Publics — Mairie de Bujumbura

Application web municipale de gestion, tarification, encaissement et supervision du stationnement public urbain pour la **Mairie de Bujumbura (République du Burundi)**.

---

## 1. Présentation de la Régie des Parkings

La **Régie des Parkings Publics Municipaux** est le service rattaché à la Mairie de Bujumbura chargé de l'organisation, du contrôle, de la facturation et du recouvrement des droits de stationnement sur les aires publiques de la capitale économique du Burundi.

## 2. Contexte du projet

Le stationnement urbain à Bujumbura (Centre-Ville, Rohero, Place de l'Indépendance, Marché Central, Quartier Asiatique) génère un flux quotidien important de véhicules particuliers, motos, minibus et camions de livraison. La gestion manuelle par carnets papier entraînait des pertes de traçabilité, des difficultés de calcul tarifaire et une consolidation financière lente.

## 3. Problématique

- Absence de suivi en temps réel de l'occupation des places par zone.
- Risques d'erreurs ou d'omissions lors du calcul des droits de stationnement et des amendes.
- Difficulté de contrôler l'activité des agents sur le terrain tout en isolant les données par zone d'affectation.
- Lenteur dans la production des bilans financiers et des rapports d'infractions.

## 4. Objectifs généraux et spécifiques

**Objectif général :** Informatiser, sécuriser et professionnaliser la gestion complète des parkings publics de la Mairie de Bujumbura.

**Objectifs spécifiques :**
- Centraliser la gestion des zones, catégories de véhicules et grilles tarifaires en **BIF**.
- Fournir aux agents de terrain une interface responsive simple et rapide pour l'entrée, le contrôle et l'encaissement.
- Garantir l'isolation stricte des données par zone (`RBAC`) entre agents et la consolidation globale pour l'administrateur.
- Assurer la traçabilité complète de toutes les opérations sensibles dans un journal d'audit (`ActivityLog`).
- Produire automatiquement des reçus thermiques, tickets PDF et rapports financiers officiels exportables en PDF.

## 5. Fonctionnement global

1. **Entrée véhicule :** L'agent (ou l'administrateur) saisit la plaque, sélectionne le type de véhicule et la zone. Le système vérifie l'unicité du stationnement actif et la capacité disponible, puis génère un ticket `BJM-YYYYMMDD-XXXXXX`.
2. **Suivi en cours :** Le tableau de bord affiche en temps réel les places occupées, places libres, la durée écoulée et le montant estimé.
3. **Sortie & encaissement :** À la sortie, le système calcule automatiquement la durée, la période de grâce, le tarif applicable (avec plafonnement journalier) et l'éventuelle amende forfaitaire d'infraction (`50 000 BIF`).
4. **Clôture & traçabilité :** Le paiement (Espèces, Lumicash, EcoCash ou Banque) clôture le ticket, libère la place, permet l'impression/téléchargement PDF du reçu et enregistre l'opération dans l'audit trail.

## 6. Acteurs du système

- **Administrateur Municipal (`ADMIN`)** : Supervise l'ensemble des zones, gère les comptes utilisateurs, la tarification, les suppressions définitives, l'audit trail et les rapports consolidés.
- **Agent de Parking / Contrôleur (`AGENT`)** : Opère sur sa zone d'affectation pour enregistrer les entrées, contrôler les véhicules stationnés, encaisser les sorties, constater les infractions et consulter les rapports de sa zone.

## 7. Types d'utilisateurs

Le modèle `CustomUser` (héritant d'`AbstractUser`) définit deux rôles applicatifs via `CustomUser.ROLE_CHOICES` :
- `ADMIN` (*Administrateur*)
- `AGENT` (*Agent de Parking / Contrôleur*)

Chaque utilisateur possède également un matricule unique optionnel (`badge_id`), un numéro de téléphone (`phone`) et une zone d'affectation (`assigned_zone`).

## 8. Rôles et permissions

| Module / Action | Administrateur (`ADMIN`) | Agent (`AGENT`) |
| :--- | :---: | :---: |
| Tableau de bord consolidé (toutes zones + graphiques) | Oui | Non (vue limitée à sa zone) |
| Enregistrement entrée & encaissement sortie | Toutes zones | Zone assignée uniquement |
| Désactivation logique d'un ticket | Oui | Zone assignée uniquement |
| Suppression physique d'un ticket | Oui | Non |
| Gestion des zones (créer, modifier, activer/désactiver) | Oui | Lecture de sa zone uniquement |
| Gestion de la tarification & types de véhicules | Oui | Lecture seule |
| Gestion des comptes utilisateurs | Oui | Non |
| Consultation du journal d'audit (`ActivityLog`) | Oui | Non |
| Rapports trafic, financier (PDF) et infractions | Toutes zones | Zone assignée uniquement |

## 9. Fonctionnalités principales

- Authentification par **nom d'utilisateur** ou **matricule** (`badge_id`).
- Contrôle d'accès par rôle et isolation des données par zone (`ParkingTicket.objects.for_user()`).
- Gestion en temps réel des places disponibles et taux d'occupation par zone.
- Calcul dynamique des frais de stationnement en BIF avec période de grâce gratuite et plafond journalier.
- Gestion des infractions municipales avec amende forfaitaire automatique de `50 000 BIF`.
- Génération de reçus thermiques imprimables (`@media print`) et PDF officiels via ReportLab.
- Rapports de trafic quotidien, rapport financier exportable en PDF A4 et suivi des dépassements (> 8h).
- Multilinguisme intégré (`Français`, `Kirundi`, `English`) via Django `i18n`.

## 10. Architecture logicielle

Le projet suit le pattern **MVT (Modèle - Vue - Template)** de Django :
- `bujumbura_parking_project/` : configuration globale (`settings.py`, `urls.py`, `wsgi.py`, `asgi.py`).
- `parking_app/` : logique métier (`models.py`, `backends.py`, `forms.py`, `views.py`, `utils.py`, `context_processors.py`, `urls.py`, `admin.py`, `tests.py`).
- `templates/` : interfaces HTML Bootstrap 5 structurées autour de `base.html` et du partiel `_sidebar_nav.html`.
- `static/` : design system CSS centralisé (`css/custom.css`) et scripts UX (`js/agent-ux.js`).

## 11. Technologies utilisées

- **Backend :** Python 3.13, Django 6.1.1
- **Base de données :** SQLite (`db.sqlite3` par défaut)
- **Génération PDF :** ReportLab 5.0.1, Pillow 12.3.0
- **Frontend :** HTML5, CSS3 (variables CSS bleu foncé/blanc/gris), JavaScript ES6, Bootstrap 5.3.3, FontAwesome 6.5.1, Chart.js 4.4.1
- **Internationalisation :** Django i18n (`locale/fr`, `locale/rn`, `locale/en`)

## 12. Organisation des dossiers

```text
gestion-parking/
├── bujumbura_parking_project/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── parking_app/
│   ├── management/commands/seed_parking_data.py
│   ├── migrations/
│   ├── admin.py
│   ├── backends.py
│   ├── context_processors.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── utils.py
│   └── views.py
├── static/
│   ├── css/custom.css
│   └── js/agent-ux.js
├── templates/
│   ├── base.html
│   └── parking_app/
│       ├── auth/
│       ├── audit/
│       ├── partials/
│       ├── reports/
│       ├── tariffs/
│       ├── tickets/
│       ├── users/
│       └── zones/
├── locale/
├── docs/
├── manage.py
├── requirements.txt
└── README.md
```

## 13. Modèle de données

- **`CustomUser`** : Utilisateurs (`username`, `role`, `badge_id`, `phone`, `assigned_zone`, `is_active`).
- **`ParkingZone`** : Zones municipales (`name`, `code`, `description`, `total_spots`, `hourly_rate_default`, `is_active`).
- **`VehicleType`** : Catégories de véhicules (`code`, `name`, `icon_class`, `default_hourly_rate`, `default_daily_rate`, `is_active`).
- **`Tariff`** : Règles tarifaires (`vehicle_type`, `zone`, `tariff_type`, `amount_bif`, `grace_period_minutes`, `max_daily_cap_bif`, `is_active`).
- **`ParkingTicket`** : Tickets de stationnement (`ticket_number`, `plate_number`, `vehicle_type`, `zone`, `entry_time`, `exit_time`, `status`, `duration_minutes`, `parking_fee`, `has_infraction`, `infraction_type`, `infraction_fine`, `amount_due`, `amount_paid`, `payment_method`, `payment_reference`, `created_by`, `closed_by`, `is_active`).
- **`ActivityLog`** : Journal d'audit immuable (`user`, `action`, `target_model`, `target_id`, `target_repr`, `details`, `ip_address`, `timestamp`).

## 14. Relations entre les entités

- `CustomUser.assigned_zone` -> `ParkingZone` (`SET_NULL`, optionnel pour les admins).
- `Tariff.vehicle_type` -> `VehicleType` (`CASCADE`).
- `Tariff.zone` -> `ParkingZone` (`CASCADE`, `null=True` pour un tarif général).
- `ParkingTicket.vehicle_type` -> `VehicleType` (`PROTECT`).
- `ParkingTicket.zone` -> `ParkingZone` (`PROTECT`).
- `ParkingTicket.created_by` / `closed_by` / `deactivated_by` -> `CustomUser` (`SET_NULL`).
- `ActivityLog.user` -> `CustomUser` (`SET_NULL`).

## 15. Fonctionnement de l'authentification

L'authentification repose sur `AUTH_USER_MODEL = 'parking_app.CustomUser'` et le backend personnalisé `parking_app.backends.MatriculeOrUsernameBackend` :
- L'utilisateur saisit son `username` ou son `badge_id` (matricule, insensible à la casse) et son mot de passe.
- Le mot de passe est vérifié via PBKDF2-SHA256 et le compte doit être actif (`is_active=True`).
- En cas d'échec, un message générique est affiché sans révéler l'existence ou le statut du compte.
- La déconnexion s'effectue exclusivement en `POST` avec jeton CSRF et journalisation dans `ActivityLog`.

## 16. Gestion des parkings et des zones

Les zones municipales sont gérées dans `/zones/`. Chaque zone calcule dynamiquement ses places occupées (`status='EN_COURS', is_active=True`), ses places disponibles et son taux d'occupation (`%`). Les administrateurs peuvent créer, modifier ou activer/désactiver une zone en `POST`.

## 17. Gestion des véhicules

Les catégories de véhicules (`Voiture de tourisme`, `Motocyclette & Bajaj`, `Minibus & Bus`, `Camion & Poids Lourd`) sont paramétrables depuis `/tariffs/` (création et modification réservées à l'administrateur) avec tarifs horaire et journalier par défaut.

## 18. Gestion des tickets

- **Entrée (`/tickets/entry/`)** : Vérifie la longueur de la plaque, l'absence de ticket déjà actif pour cette plaque et la disponibilité dans la zone.
- **Sortie (`/tickets/<pk>/checkout/`)** : Calcule durée + tarif + amende éventuelle, valide côté serveur que `amount_paid >= expected_due`, enregistre le règlement et libère la place.
- **Consultation & Impression** : Détail (`/tickets/<pk>/`), reçu web imprimable (`/tickets/<pk>/print/`), PDF ReportLab (`/tickets/<pk>/pdf/`).
- **Annulation / Suppression** : Désactivation logique avec motif obligatoire (`/tickets/<pk>/deactivate/`) et suppression définitive réservée à l'administrateur (`/tickets/<pk>/delete/`).

## 19. Gestion des tarifs

La méthode `ParkingTicket.calculate_bill()` recherche un tarif actif spécifique à la zone et au type de véhicule, sinon un tarif général (`zone=None`), puis applique la période de grâce (15 min par défaut), le calcul à l'heure entamée (`math.ceil`) et le plafonnement journalier par tranche de 24h.

## 20. Gestion des recettes

Les recettes sont agrégées à partir des tickets clôturés (`status='PAYE'`, `is_active=True`) sur `amount_paid` en Francs Burundi (`BIF`), avec ventilation par zone, par catégorie de véhicule et par mode de paiement (`Espèces`, `Lumicash`, `EcoCash`, `Banque`).

## 21. Gestion des rapports

Le centre des rapports (`/reports/`) donne accès à :
- **Rapport financier (`/reports/financial/`)** avec export PDF A4 officiel (`?export=pdf`).
- **Bilan des flux (`/reports/traffic/`)** filtrable par plage de dates et imprimable.
- **Liste des infractions et dépassements (`/reports/violations/`)** configurable par seuil horaire (4h, 6h, 8h, 12h, 24h).

## 22. Gestion des agents

Les administrateurs gèrent les comptes dans `/users/` : création (`username`, `role`, `badge_id`, `phone`, `assigned_zone`, mot de passe validé), modification, réinitialisation du mot de passe et activation/désactivation sécurisée en `POST`.

## 23. Gestion des audits

Toute action clé (`CONNEXION`, `DECONNEXION`, `ENTREE_VEHICULE`, `SORTIE_PAIEMENT`, `INFRACTION_CONSTATEE`, `ANNULATION_TICKET`, `CREATION`, `MODIFICATION`, `ACTIVATION`, `DESACTIVATION`, `SUPPRESSION`) est enregistrée dans `ActivityLog` avec l'acteur, l'entité ciblée, l'horodatage et l'adresse IP. La consultation (`/audit/`) est réservée aux administrateurs.

## 24. Installation

```bash
git clone <url-du-depot>
cd gestion-parking
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 25. Configuration

Les paramètres principaux sont définis dans `bujumbura_parking_project/settings.py` (fuseau `Africa/Bujumbura`, langue `fr`, devise `BIF`, modèle `parking_app.CustomUser`, backend `MatriculeOrUsernameBackend`).

## 26. Variables d'environnement

| Variable | Description | Valeur par défaut (dev) |
| :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` | Clé secrète cryptographique Django | Clé de développement uniquement |
| `DJANGO_DEBUG` | Activation du mode debug (`True`/`False`) | `True` |
| `DJANGO_ALLOWED_HOSTS` | Hôtes autorisés séparés par des virgules | `127.0.0.1,localhost,testserver` |
| `DJANGO_SECURE_COOKIES` | Force `SESSION_COOKIE_SECURE` et `CSRF_COOKIE_SECURE` hors debug | `True` |
| `BJM_SEED_ADMIN_PASSWORD` | Mot de passe initial pour `seed_parking_data` (si création) | Aléatoire si absent |
| `BJM_SEED_AGENT_PASSWORD` | Mot de passe initial agents pour `seed_parking_data` (si création) | Aléatoire si absent |

## 27. Migration de la base de données

```bash
python manage.py migrate
```

Pour initialiser les zones, catégories de véhicules et tarifs de référence sans réinitialiser la base existante :
```bash
python manage.py seed_parking_data
```

## 28. Démarrage du serveur

```bash
python manage.py runserver
```
Accès local : `http://127.0.0.1:8000/` (interface d'administration Django : `http://127.0.0.1:8000/admin/`).

## 29. Tests

```bash
python manage.py test
python manage.py check
```
La suite comprend des tests unitaires et fonctionnels couvrant l'authentification par identifiant et matricule, l'isolation RBAC par zone, la protection des routes, les workflows d'entrée/sortie/infraction, les rapports, l'export PDF et l'internationalisation.

## 30. Déploiement

En production : définir `DJANGO_DEBUG=False`, fournir une clé `DJANGO_SECRET_KEY` forte, configurer `DJANGO_ALLOWED_HOSTS`, exécuter `python manage.py collectstatic`, utiliser un serveur WSGI/ASGI (`gunicorn` / `uvicorn`) derrière un reverse proxy HTTPS (Nginx) et sauvegarder régulièrement la base de données. Voir [docs/INSTALLATION_ET_DEPLOIEMENT.md](docs/INSTALLATION_ET_DEPLOIEMENT.md).

## 31. Maintenance et évolutions

- Consulter régulièrement `/audit/` et les journaux applicatifs.
- Effectuer des sauvegardes planifiées de la base avant toute migration.
- Évolutions envisageables : passage à PostgreSQL en production multi-postes, intégration directe des API mobiles Lumicash/EcoCash, génération de QR codes sur les tickets imprimés.

---

## Documentation détaillée

- [Présentation du projet](docs/PRESENTATION_PROJET.md)
- [Architecture technique](docs/ARCHITECTURE_TECHNIQUE.md)
- [Guide utilisateur](docs/GUIDE_UTILISATEUR.md)
- [Guide d'administration](docs/GUIDE_ADMINISTRATION.md)
- [Guide de gestion des accès](docs/GUIDE_GESTION_DES_ACCES.md)
- [Base de données](docs/BASE_DE_DONNEES.md)
- [Documentation API](docs/API_DOCUMENTATION.md)
- [Installation et déploiement](docs/INSTALLATION_ET_DEPLOIEMENT.md)
- [Sécurité](docs/SECURITE.md)
- [Tests et validation](docs/TESTS_ET_VALIDATION.md)
