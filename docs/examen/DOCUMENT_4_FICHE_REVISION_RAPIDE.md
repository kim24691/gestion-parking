# DOCUMENT 4 — FICHE DE RÉVISION RAPIDE (EXAMEN PYTHON DJANGO)

**Projet :** Régie des Parkings Publics — Mairie de Bujumbura (`parking_app`)

---

## 1. Chemins des fichiers essentiels

| Rôle | Chemin exact |
| :--- | :--- |
| Configuration Django | `bujumbura_parking_project/settings.py` |
| URLs racines | `bujumbura_parking_project/urls.py` |
| Modèles (BDD + métier) | `parking_app/models.py` |
| Authentification username/matricule | `parking_app/backends.py` |
| Formulaires & validations | `parking_app/forms.py` |
| Vues (contrôleurs) | `parking_app/views.py` |
| Routes de l'application | `parking_app/urls.py` |
| Décorateurs, Audit, PDF | `parking_app/utils.py` |
| Contexte global templates | `parking_app/context_processors.py` |
| Admin Django | `parking_app/admin.py` |
| Tests automatisés (21 tests) | `parking_app/tests.py` |
| Gabarit maître + menu partagé | `templates/base.html`, `templates/parking_app/partials/_sidebar_nav.html` |
| Page de connexion & Dashboard | `templates/parking_app/auth/login.html`, `templates/parking_app/dashboard.html` |
| Styles CSS & Impression | `static/css/custom.css` |
| Scripts UX JavaScript | `static/js/agent-ux.js` |

---

## 2. Les 6 Modèles (`parking_app/models.py`)

- `CustomUser(AbstractUser)` : `role` (`ADMIN`/`AGENT`), `badge_id` (unique), `phone`, `assigned_zone` (FK `ParkingZone`). Méthodes : `is_admin_user()`, `is_agent_user()`.
- `ParkingZone` : `name`, `code`, `total_spots`, `hourly_rate_default`, `is_active`. Méthodes : `get_occupied_spots()`, `get_available_spots()`, `get_occupancy_rate()`.
- `VehicleType` : `code`, `name`, `icon_class`, `default_hourly_rate`, `default_daily_rate`, `is_active`.
- `Tariff` : `vehicle_type` (FK), `zone` (FK nullable), `tariff_type` (`HOURLY`/`DAILY`/`FIXED`), `amount_bif`, `grace_period_minutes`, `max_daily_cap_bif`, `is_active`.
- `ParkingTicket` : `ticket_number`, `plate_number`, `vehicle_type` (PROTECT), `zone` (PROTECT), `entry_time`, `exit_time`, `status` (`EN_COURS`/`PAYE`/`ANNULE`/`EN_INFRACTION`), `has_infraction`, `infraction_fine` (`50_000`), `amount_due`, `amount_paid`, `payment_method`, `created_by`, `closed_by`, `deactivated_by`, `is_active`. Manager : `ParkingTicket.objects.for_user(user)`. Méthode clé : `calculate_bill()`.
- `ActivityLog` : `user`, `action`, `target_model`, `target_id`, `target_repr`, `details`, `ip_address`, `timestamp`.

---

## 3. Fonctions et classes importantes

- `MatriculeOrUsernameBackend.authenticate()` (`parking_app/backends.py`) : login par `username` ou `badge_id`.
- `admin_required` / `agent_or_admin_required` (`parking_app/utils.py`) : contrôle des rôles côté serveur.
- `log_activity(request, action, target_model, target_id, target_repr, details)` (`parking_app/utils.py`) : enregistrement audit trail.
- `generate_ticket_number()` (`parking_app/utils.py`) : génère `BJM-YYYYMMDD-XXXXXX` sans collision.
- `generate_ticket_pdf()` / `generate_financial_report_pdf()` (`parking_app/utils.py`) : génération PDF ReportLab.
- `get_scoped_tickets(user)` / `get_scoped_zones(user)` (`parking_app/views.py`) : isolation RBAC par zone.

---

## 4. Routes principales (`parking_app/urls.py`)

| URL | Vue | Nom (`{% url %}`) | Accès |
| :--- | :--- | :--- | :--- |
| `/` | `dashboard` | `dashboard` | Connecté (vue adaptée au rôle) |
| `/login/` | `login_view` | `login` | Public |
| `/logout/` | `logout_view` | `logout` | Connecté (`POST` uniquement) |
| `/profile/` | `profile_view` | `profile` | Connecté |
| `/tickets/` | `ticket_list` | `ticket_list` | Connecté (scopé par zone) |
| `/tickets/entry/` | `ticket_entry` | `ticket_entry` | Connecté (zone agent forcée) |
| `/tickets/<pk>/` | `ticket_detail` | `ticket_detail` | Connecté (scopé par zone) |
| `/tickets/<pk>/checkout/` | `ticket_checkout` | `ticket_checkout` | Connecté (scopé par zone) |
| `/tickets/<pk>/print/` & `/pdf/` | `ticket_print`, `ticket_pdf` | `ticket_print`, `ticket_pdf` | Connecté (scopé par zone) |
| `/tickets/<pk>/deactivate/` | `ticket_deactivate` | `ticket_deactivate` | Connecté (scopé par zone) |
| `/tickets/<pk>/delete/` | `ticket_delete` | `ticket_delete` | `ADMIN` uniquement |
| `/zones/` (+ `create/`, `edit/`, `toggle/`) | `zone_*` | `zone_list`, etc. | Lecture scopée / CRUD `ADMIN` |
| `/tariffs/` (+ `create/`, `edit/`, `delete/`) | `tariff_*`, `vehicle_type_*` | `tariff_list`, etc. | Lecture tous / CRUD `ADMIN` |
| `/users/` (+ `create/`, `edit/`, `toggle/`) | `user_*` | `user_list`, etc. | `ADMIN` uniquement |
| `/audit/` | `audit_log_list` | `audit_log_list` | `ADMIN` uniquement |
| `/reports/` (+ `traffic/`, `financial/`, `violations/`) | `report_*` | `reports_dashboard`, etc. | Connecté (scopé par zone) |
| `/api/dashboard-chart-data/` | `api_dashboard_chart_data` | `api_dashboard_chart_data` | `ADMIN` (`403` si agent) |

---

## 5. Classes CSS clés (`static/css/custom.css`)

- **Tokens `:root` :** `--bjm-navy` (`#0F294A`), `--bjm-white` (`#FFFFFF`), `--bjm-bg` (`#F8FAFC`), `--bjm-navy-tint` (`#EFF3F8`), `--bjm-border`, `--bjm-sidebar-width` (`264px`).
- **Layout :** `.login-page`, `.login-card`, `.sidebar`, `.top-navbar`, `.content-body`, `.mobile-bottom-bar`.
- **Boutons & Badges :** `.btn-primary`, `.btn-outline-primary`, `.btn-outline-secondary`, `.btn-touch`, `.bjm-badge-solid`, `.bjm-badge-outline`, `.bjm-badge-subtle`, `.bjm-badge-muted`, `.bjm-badge-alert`.
- **Composants :** `.stat-card`, `.plate-badge`, `.table-mobile-cards`, `.receipt-box`, `.no-print`, `@media print`.

---

## 6. Aide-mémoire des modifications courantes

- **Couleur globale / Menu / Boutons :** Modifier `:root` ou `.btn-primary` dans `static/css/custom.css` + `Ctrl+Shift+R`.
- **Ajouter un lien au menu :** Éditer `templates/parking_app/partials/_sidebar_nav.html`.
- **Ajouter un champ en BDD :** `models.py` → `makemigrations` → `migrate` → `forms.py` → template `*_form.html`.
- **Restreindre une page à l'admin :** Remplacer `@login_required` par `@admin_required` dans `parking_app/views.py`.
- **Changer une validation :** Modifier `clean_<champ>()` dans `parking_app/forms.py`.
- **Modifier un message flash :** Éditer `messages.success(...)` / `messages.error(...)` dans `parking_app/views.py`.

---

## 7. Commandes essentielles

```bash
cd /home/akilimali/projects/gestion-parking
source .venv/bin/activate
python manage.py check                                # Vérifier erreurs de config
python manage.py makemigrations && python manage.py migrate  # Mettre à jour SQLite
python manage.py runserver                            # Démarrer sur http://127.0.0.1:8000/
python manage.py test                                 # Lancer les 21 tests
cp db.sqlite3 db.sqlite3.backup                       # Sauvegarder la base
```
