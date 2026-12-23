# Documentation des Routes & API

## 1. Routes Web (`parking_app/urls.py`)

### Authentification & Profil
- `GET/POST /login/` (`login`) : Connexion par identifiant ou matricule.
- `POST /logout/` (`logout`) : Déconnexion sécurisée (POST uniquement, jeton CSRF requis).
- `GET/POST /profile/` (`profile`) : Profil utilisateur, statistiques du jour et changement de mot de passe.
- `POST /i18n/setlang/` (`set_language`) : Changement de langue (`fr`, `rn`, `en`).

### Tableau de bord
- `GET /` (`dashboard`) : Tableau de bord adaptatif (consolidé pour `ADMIN`, scopé par zone pour `AGENT`).

### Tickets & Stationnement
- `GET /tickets/` (`ticket_list`) : Recherche et pagination des tickets (scopée par zone pour les agents).
- `GET/POST /tickets/entry/` (`ticket_entry`) : Enregistrement d'une entrée véhicule.
- `GET /tickets/<int:pk>/` (`ticket_detail`) : Détails d'un ticket.
- `GET/POST /tickets/<int:pk>/checkout/` (`ticket_checkout`) : Calcul des frais, infraction éventuelle et encaissement.
- `GET /tickets/<int:pk>/print/` (`ticket_print`) : Vue d'impression thermique.
- `GET /tickets/<int:pk>/pdf/` (`ticket_pdf`) : Génération PDF ReportLab du ticket.
- `GET/POST /tickets/<int:pk>/deactivate/` (`ticket_deactivate`) : Annulation logique avec motif obligatoire.
- `GET/POST /tickets/<int:pk>/delete/` (`ticket_delete`) : Suppression physique définitive (`ADMIN` uniquement).

### Zones, Tarifs, Utilisateurs & Audit
- `GET /zones/` (`zone_list`) : Liste des zones (scopée pour les agents).
- `GET/POST /zones/create/` (`zone_create`), `GET/POST /zones/<int:pk>/edit/` (`zone_edit`), `POST /zones/<int:pk>/toggle/` (`zone_toggle_status`) : Réservés à `ADMIN`.
- `GET /tariffs/` (`tariff_list`) : Consultation de la grille tarifaire.
- `GET/POST /tariffs/create/`, `edit/`, `delete/`, `vehicle-types/create/`, `edit/` : Réservés à `ADMIN`.
- `GET /users/`, `create/`, `edit/`, `POST /users/<int:pk>/toggle/` : Réservés à `ADMIN`.
- `GET /audit/` (`audit_log_list`) : Consultation du journal d'audit (`ADMIN` uniquement).

### Rapports
- `GET /reports/` (`reports_dashboard`)
- `GET /reports/traffic/` (`report_daily_traffic`)
- `GET /reports/financial/` (`report_financial`) — supporte `&export=pdf`
- `GET /reports/violations/` (`report_violations`) — paramètre `?hours=<int>`

## 2. Endpoint JSON

### `GET /api/dashboard-chart-data/` (`api_dashboard_chart_data`)
- **Accès :** Authentifié avec rôle `ADMIN` uniquement (`403 Forbidden` pour un `AGENT`).
- **Réponse `200 OK` :**
```json
{
  "days_labels": ["15/12", "16/12", "..."],
  "days_revenue": [0, 12000, "..."],
  "days_entries": [0, 5, "..."],
  "zone_names": ["Centre-Ville", "Rohero", "..."],
  "zone_revenues": [5000, 3000, "..."],
  "zone_entries": [2, 1, "..."]
}
```
