# Tests et Validation

## 1. Exécution de la suite de tests automatisés

```bash
source .venv/bin/activate
python manage.py test
python manage.py check
```

## 2. Couverture de tests (`parking_app/tests.py`)

La suite automatisée comporte **19 tests** répartis en deux classes :

### `ParkingSystemMunicipalTests` (11 tests métier)
1. `test_zone_availability_calculation` : calcul temps réel des places occupées, libres et du taux d'occupation.
2. `test_ticket_billing_calculation` : période de grâce (15 min) et facturation horaire en BIF.
3. `test_authentication_and_audit_trail` : connexion et création de l'entrée `CONNEXION` dans `ActivityLog`.
4. `test_vehicle_entry_flow` : entrée véhicule, normalisation plaque en majuscules, préfixe `BJM-`, audit `ENTREE_VEHICULE`.
5. `test_vehicle_checkout_flow` : sortie, encaissement Lumicash, libération de place, audit `SORTIE_PAIEMENT`.
6. `test_ticket_logical_deactivation` : désactivation logique avec motif obligatoire.
7. `test_admin_access_control` : restriction de `/users/` à l'administrateur.
8. `test_financial_report_and_pdf_export` : génération web et PDF du rapport financier.
9. `test_language_switch_and_i18n` : bascule dynamique de langue (`rn`, `en`).
10. `test_infraction_automatic_fine_50000_bif` : ajout automatique de l'amende forfaitaire de `50 000 BIF` et audit `INFRACTION_CONSTATEE`.
11. `test_agent_zone_isolation_rbac` : isolation stricte des tickets entre zones.

### `SecurityAndComprehensiveWorkflowTests` (8 tests sécurité & workflows)
12. `test_login_page_exposes_no_credentials` : absence d'identifiants/mots de passe exposés sur `/login/`.
13. `test_login_with_username_and_matricule_for_all_roles` : connexion par identifiant et matricule pour admin, agent Rohero et agent Centre-Ville, et redirection vers le tableau de bord adapté.
14. `test_generic_error_on_invalid_or_inactive_login` : message d'erreur générique identique sur échec ou compte désactivé.
15. `test_logout_requires_post_and_clears_session` : rejet `405` sur `GET /logout/` et invalidation de session sur `POST /logout/`.
16. `test_anonymous_route_protection` : redirection vers `/login/` de toutes les routes privées pour un visiteur anonyme.
17. `test_agent_restricted_from_admin_modules` : blocage des agents sur `/users/`, `/zones/create/`, `/tariffs/create/`, `/audit/` et `/api/dashboard-chart-data/`.
18. `test_user_zone_tariff_crud_and_post_toggles` : création utilisateurs/zones/tarifs et vérification `405` sur `GET` des endpoints toggle.
19. `test_checkout_rejects_underpayment_and_reports_handle_bad_params` : rejet d'un encaissement inférieur au montant dû et résistance des rapports aux paramètres malformés.

## 3. Résultat observé après refonte

- `python manage.py test` : **19 tests exécutés, 19 succès (OK)**.
- `python manage.py check` : **0 erreur**.
- `python manage.py makemigrations --check --dry-run` : **No changes detected**.
