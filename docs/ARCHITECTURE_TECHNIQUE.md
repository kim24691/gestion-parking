# Architecture Technique

## 1. Vue d'ensemble

L'application repose sur **Django 6.1.1** (Python 3.13) selon l'architecture **MVT (Modèle – Vue – Template)** avec une application métier unique (`parking_app`) et un projet de configuration (`bujumbura_parking_project`).

## 2. Structure des modules Python

- `bujumbura_parking_project/settings.py` : Configuration Django, `AUTH_USER_MODEL`, `AUTHENTICATION_BACKENDS`, variables d'environnement, fuseau horaire `Africa/Bujumbura`, internationalisation (`fr`, `rn`, `en`) et durcissement des cookies de session.
- `bujumbura_parking_project/urls.py` : Routage racine (`/admin/`, `/i18n/`, et inclusion de `parking_app.urls`).
- `parking_app/models.py` : Modèles ORM (`CustomUser`, `ParkingZone`, `VehicleType`, `Tariff`, `ParkingTicket`, `ActivityLog`) et `ParkingTicketManager.for_user()` pour le scoping par rôle/zone.
- `parking_app/backends.py` : Backend `MatriculeOrUsernameBackend` permettant la connexion par `username` ou `badge_id`.
- `parking_app/forms.py` : Formulaires Django avec `BootstrapFormMixin`, validation des mots de passe, normalisation des plaques et des matricules.
- `parking_app/views.py` : Vues fonctionnelles protégées par `@login_required`, `@admin_required` et `@require_POST` pour les mutations sensibles.
- `parking_app/utils.py` : Journalisation d'audit (`log_activity`), génération de numéros de tickets sans collision (`generate_ticket_number`), décorateurs RBAC et génération de PDF ReportLab.
- `parking_app/context_processors.py` : Variables globales de contexte (`APP_NAME`, `CITY_NAME`, `CURRENCY`, compteurs globaux).

## 3. Architecture Frontend

- **Feuille de style unique (`static/css/custom.css`)** : Design tokens CSS (`--bjm-navy`, `--bjm-white`, gris neutres), surcharges Bootstrap 5, mise en page sidebar/topbar/mobile-bottom-bar, transformation `table-mobile-cards` sous `768px` et styles `@media print`.
- **JavaScript modulaire (`static/js/agent-ux.js`)** : Formatage en temps réel des plaques, calculateur de monnaie en BIF, génération `data-label` mobile, bascule affichage/masquage des mots de passe et protection anti-double soumission des formulaires.
- **Templates (`templates/`)** : `base.html`, partiel partagé `parking_app/partials/_sidebar_nav.html` et vues par module (`auth/`, `tickets/`, `zones/`, `tariffs/`, `users/`, `audit/`, `reports/`).

## 4. Flux de données & Isolation RBAC

1. Chaque requête authentifiée sur les tickets passe par `ParkingTicket.objects.for_user(request.user)` (ou `get_scoped_tickets()`).
2. Un utilisateur `ADMIN` accède à toutes les zones, à la gestion des utilisateurs, au CRUD des zones/tarifs et à l'audit trail (`/audit/`).
3. Un utilisateur `AGENT` est restreint à `request.user.assigned_zone` pour les entrées, sorties, listes de tickets, zones et rapports.
4. Toutes les mutations critiques sont journalisées de façon synchrone dans `ActivityLog`.
