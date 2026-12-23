# DOCUMENT 1 — RAPPORT D'AUDIT ET DE CONFORMITÉ AU CAHIER DES CHARGES

**Cours :** Programmation en Python (BAC 2 Génie Logiciel)  
**Institution :** Bujumbura International University (BIU)  
**Projet évalué :** Application Web de Gestion des Parkings Publics — Mairie de Bujumbura (`parking_app`)  
**Type choisi dans l'énoncé officiel :** Option 1 — *Application Web*

---

## 1. Synthèse exécutive de l'audit

L'application web `gestion-parking` (Django 6.1.1 / Python 3.13 / SQLite) a été auditée sur la base du document officiel d'examen (Option *Application Web*).  
Après analyse complète du code source, vérification en base de données réelle et exécution de **21 tests automatisés**, l'application satisfait l'ensemble des exigences fonctionnelles et de sécurité attendues pour la soutenance et l'examen pratique, avec quelques points d'amélioration mineurs documentés en section 6.

---

## 2. Matrice de conformité aux exigences du professeur

| Catégorie | Exigence du cahier des charges | Statut | Preuves observées dans le code et la base de données |
| :--- | :--- | :---: | :--- |
| **A. Authentification & autorisations** | Authentification des utilisateurs | **Conforme** | `login_view` (`parking_app/views.py`), `UserLoginForm` (`parking_app/forms.py`), backend `MatriculeOrUsernameBackend` (`parking_app/backends.py`), template `templates/parking_app/auth/login.html`. Connexion par `username` ou `badge_id` vérifiée en base sur `admin`, `agent_rohero`, `agent_centre`, `controleur`. |
| | Administrateurs : toutes les autorisations | **Conforme** | `CustomUser.is_admin_user()` (`role == 'ADMIN' or is_superuser`). Accès consolidé dans `dashboard`, CRUD complet zones/tarifs/véhicules/utilisateurs, suppression physique `ticket_delete`, consultation `audit_log_list`, API `api_dashboard_chart_data`. |
| | Utilisateurs ordinaires : autorisations limitées | **Conforme** | Rôle `AGENT` : restreint à `user.assigned_zone` via `ParkingTicket.objects.for_user(request.user)` et `get_scoped_zones(request.user)`. |
| | Restrictions appliquées côté serveur | **Conforme** | Décorateurs `@login_required`, `@admin_required` (`parking_app/utils.py`), `@require_POST` sur `logout_view`, `zone_toggle_status`, `user_toggle_status`, contrôle `is_admin_user()` sur `api_dashboard_chart_data` (`403`) et filtrage ORM `for_user()` retournant `404` hors zone. |
| | Protection contre l'accès direct aux URL protégées | **Conforme** | Testé sur 12 URL protégées (redirection `302` vers `/login/`) et 5 routes admin testées avec un agent (redirection `302` + `403` sur l'API). |
| | Sessions et déconnexion | **Conforme** | `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_AGE = 28800`, `logout_view` en `POST` avec jeton CSRF détruisant la session et journalisant `DECONNEXION`. |
| **B. Historique des activités** | Qui, quoi, sur quel élément, date/heure | **Conforme** | Modèle `ActivityLog` (`parking_app/models.py`) + helper `log_activity()` (`parking_app/utils.py`) enregistrant `user`, `action`, `target_model`, `target_id`, `target_repr`, `details`, `ip_address`, `timestamp`. |
| | Journalisation ajouts, modifs, suppressions, désactivations, permissions | **Conforme** | Tracé sur `CONNEXION`, `DECONNEXION`, `ENTREE_VEHICULE`, `SORTIE_PAIEMENT`, `INFRACTION_CONSTATEE`, `ANNULATION_TICKET`, `CREATION`, `MODIFICATION` (incluant diff rôle/zone/statut/matricule/mot de passe dans `user_edit`), `ACTIVATION`, `DESACTIVATION`, `SUPPRESSION`. |
| | Protection contre falsification/suppression par utilisateurs ordinaires | **Conforme** | `/audit/` protégé par `@admin_required` ; aucune vue de modification/suppression d'audit ; `ActivityLogAdmin` interdit ajout, modification et suppression (`has_add_permission`, `has_change_permission`, `has_delete_permission` = `False`). |
| **C. Gestion des données (CRUD + Recherche)** | Utilisateurs (`CustomUser`) | **Conforme** | Ajout (`user_create`), modification (`user_edit`), affichage (`user_list`), désactivation/activation (`user_toggle_status`), recherche (`?q=` & `?role=`). |
| | Tickets (`ParkingTicket`) | **Conforme** | Ajout (`ticket_entry`), modification/clôture (`ticket_checkout`), affichage (`ticket_list`, `ticket_detail`), désactivation logique (`ticket_deactivate`), suppression définitive admin (`ticket_delete`), recherche multi-critères (`q`, `zone`, `vehicle_type`, `status`, `date_from`, `date_to`). |
| | Zones (`ParkingZone`) | **Conforme** | Ajout (`zone_create`), modification (`zone_edit`), affichage (`zone_list`), désactivation/activation (`zone_toggle_status`), recherche (`?q=` ajoutée lors de l'audit). |
| | Tarifs & Types de véhicules (`Tariff`, `VehicleType`) | **Conforme** | Ajout (`tariff_create`, `vehicle_type_create`), modification (`tariff_edit`, `vehicle_type_edit`), affichage (`tariff_list`), suppression (`tariff_delete`), désactivation via `is_active`, recherche/filtre (`?q=` et `?tariff_type=` ajoutés lors de l'audit). |
| **D. Rapports et impression** | Rapports adaptés au domaine (entrées, sorties, hebdomadaire, anomalies) | **Conforme** | `report_daily_traffic` (entrées/sorties par jour + tableau hebdomadaire par semaine ISO), `report_financial` (recettes en BIF par zone, véhicule, mode de paiement), `report_violations` (dépassements > 8h et infractions). |
| | Exactitude des données | **Conforme** | Calculé directement par requêtes ORM agrégées (`Sum('amount_paid')`, `Count`) scopées par `ParkingTicket.objects.for_user()`. |
| | Impression et mise en page | **Conforme** | Boutons `window.print()` avec règles `@media print` dans `static/css/custom.css` + en-têtes/signatures `d-print-block` dans les rapports + génération PDF ReportLab (`ticket_pdf` et `report_financial?export=pdf`). |
| **E. Interface utilisateur** | Forme visible et icônes des boutons | **Conforme** | Boutons Bootstrap 5 avec bordures/fonds contrastés et icônes FontAwesome 6.5 sur toutes les actions. |
| | Cohérence des couleurs entre parties similaires | **Conforme** | Charte centralisée par variables CSS dans `static/css/custom.css` (`--bjm-navy: #0F294A`, `--bjm-white: #FFFFFF`, gris neutres). |
| | Propreté, compréhension, suppression des redondances | **Conforme** | Navigation factorisée (`_sidebar_nav.html`), suppression de `theme.js`, suppression des identifiants publics de `login.html`, correction des graphiques `Chart.js`. |
| **F. Partage des données entre utilisateurs** | Données utilisables entre utilisateurs autorisés | **Conforme** | Un ticket créé par un agent dans une zone est visible et traitable par un autre agent de la même zone et par l'administrateur, tout en restant inaccessible (`404`) à un agent d'une autre zone. |

---

## 3. Cartographie résumée de l'architecture auditée

- **Langage & Framework :** Python 3.13, Django 6.1.1, ReportLab 5.0.1, Pillow 12.3.0.
- **Projet Django :** `bujumbura_parking_project/` (`settings.py`, `urls.py`, `wsgi.py`, `asgi.py`).
- **Application métier :** `parking_app/` (`models.py`, `backends.py`, `forms.py`, `views.py`, `utils.py`, `urls.py`, `admin.py`, `context_processors.py`, `tests.py`, `migrations/0001..0002`).
- **Base de données :** `db.sqlite3` (5 utilisateurs, 5 zones, 4 types de véhicules, 8 tarifs, 35 tickets, 61 entrées d'audit au moment de l'audit).
- **Frontend :** `templates/` (24 templates + `base.html` + `_sidebar_nav.html`), `static/css/custom.css`, `static/js/agent-ux.js`, CDN Bootstrap 5.3.3, FontAwesome 6.5.1, Chart.js 4.4.1.

---

## 4. Problèmes détectés et corrections réalisées lors de cet audit

1. **Journalisation incomplète des changements de permissions (`parking_app/views.py` — `user_edit`) :**
   - *Constat :* La modification d'un utilisateur n'enregistrait pas quels champs de permission (`role`, `assigned_zone`, `is_active`, réinitialisation de mot de passe) avaient changé, et un administrateur pouvait décocher `is_active` sur son propre compte.
   - *Correction :* Calcul du diff avant/après sauvegarde enregistré dans `ActivityLog.details` et blocage de l'auto-désactivation dans `user_edit`.
2. **Suppression possible des logs d'audit dans Django Admin (`parking_app/admin.py` — `ActivityLogAdmin`) :**
   - *Constat :* `has_add_permission` et `has_change_permission` étaient à `False`, mais pas `has_delete_permission`.
   - *Correction :* Ajout de `has_delete_permission(self, request, obj=None): return False`.
3. **Absence de recherche dans les modules Zones et Tarifs (`views.py`, `zone_list.html`, `tariff_list.html`) :**
   - *Constat :* Les tickets et utilisateurs avaient une recherche fonctionnelle, mais pas les zones ni les tarifs.
   - *Correction :* Ajout du filtrage `?q=` sur `zone_list` et `?q=` + `?tariff_type=` sur `tariff_list`.
4. **Absence d'agrégation hebdomadaire explicite dans le bilan de trafic (`views.py`, `report_traffic.html`) :**
   - *Constat :* Le rapport `report_daily_traffic` n'affichait que les lignes journalières.
   - *Correction :* Ajout de `weekly_summary` (regroupement par semaine ISO) et affichage du tableau *Statistiques Hebdomadaires* imprimable.
5. **Graphiques statistiques non affichés (`dashboard.html`) :**
   - *Constat (corrigé précédemment dans la session) :* Des apostrophes non échappées dans les chaînes `{% trans %}` cassaient le JS de `Chart.js`.
   - *Correction :* Extraction via `{% trans ... as ... %}` et filtre `|escapejs`, validé par `node --check` dans les 3 langues (`fr`, `rn`, `en`).

---

## 5. Tests réels exécutés et résultats

1. **Suite automatisée Django (`.venv/bin/python manage.py test`) :** **21 tests exécutés sur 21 — `OK`** couvrant :
   - Calcul des places, tarification dynamique en BIF (période de grâce, heures entamées) et amende forfaitaire de `50 000 BIF`.
   - Connexion admin/agents par identifiant et par matricule, message générique en cas d'échec ou compte inactif, déconnexion `POST`.
   - Protection des 12 routes privées (redirection `302`) et blocage des modules admin pour les agents (`302` / `403`).
   - Isolation RBAC entre zones et partage de données entre deux agents d'une même zone + administrateur.
   - CRUD complet (tickets, utilisateurs, zones, tarifs), recherche multi-modules, audit trail (incluant diff rôle/zone et immutabilité `ActivityLogAdmin`).
   - Rapports (trafic quotidien + hebdomadaire, financier web & PDF ReportLab, dépassements), multilinguisme (`fr`, `rn`, `en`).
   - Cas d'erreur : mauvais mot de passe, champs obligatoires vides, objet inexistant (`404`), doublon de plaque active, sous-paiement au guichet, paramètres de dates/seuils invalides.
2. **Vérifications Django (`manage.py check`, `manage.py makemigrations --check --dry-run`) :** **0 erreur, aucune migration en attente**.
3. **Validation syntaxe JS (`node --check`) :** **OK** sur `dashboard` (`fr`, `rn`, `en`) et `ticket_checkout`.

---

## 6. Éléments restants à connaître / améliorer hors examen

- **Règles `DAILY` et `FIXED` dans `ParkingTicket.calculate_bill()` :** `calculate_bill()` (`parking_app/models.py`) recherche actuellement un tarif `HOURLY` (ou retombe sur `default_hourly_rate`) et plafonne avec `default_daily_rate` ; les entrées `DAILY`/`FIXED` dans `Tariff` sont affichées dans la grille tarifaire mais ne remplacent pas le calcul horaire dans `calculate_bill()`.
- **Déploiement production :** En local, `DEBUG=True` par défaut si `DJANGO_DEBUG` n'est pas défini et les bibliothèques frontend (Bootstrap, FontAwesome, Chart.js) sont chargées via CDN (nécessite une connexion Internet lors de la démonstration).
- **Impression physique :** Vérifiée via CSS `@media print` et génération binaire PDF ReportLab (`application/pdf`), non testée sur une imprimante thermique matérielle.
