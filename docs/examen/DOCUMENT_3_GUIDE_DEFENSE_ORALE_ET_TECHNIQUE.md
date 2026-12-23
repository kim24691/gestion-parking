# DOCUMENT 3 — GUIDE DE DÉFENSE ORALE ET TECHNIQUE (SOUTENANCE BAC 2)

**Cours :** Programmation en Python — Bujumbura International University (BIU)  
**Projet :** Application Web de Gestion des Parkings Publics — Mairie de Bujumbura (`parking_app`)

---

## 1. Pitch de présentation (2 à 3 minutes devant le jury)

> « Monsieur / Madame le Professeur, notre application web est un système municipal de gestion des parkings publics conçu pour la **Mairie de Bujumbura** en **Python 3.13** et **Django 6.1.1**, avec une base de données **SQLite**.  
> Elle suit l'architecture **MVT (Modèle – Vue – Template)** et répond à l'ensemble des exigences du cahier des charges :
> 1. **Authentification et autorisations différenciées (RBAC) :** Les utilisateurs se connectent par identifiant ou matricule. L'Administrateur dispose de tous les droits consolidés sur l'ensemble des zones, tandis que chaque Agent de parking est isolé côté serveur sur sa zone d'affectation.
> 2. **Gestion complète des données (CRUD + recherche) :** Ajout, modification, affichage, désactivation/suppression et recherche sur les tickets, les utilisateurs, les zones, les catégories de véhicules et les tarifs en Francs Burundi (BIF).
> 3. **Historique complet des activités (Audit Trail) :** Chaque connexion, entrée, sortie, infraction, modification de permission ou suppression est tracée automatiquement dans `ActivityLog` avec l'utilisateur, la date/heure et l'adresse IP, sans possibilité de falsification.
> 4. **Rapports et impression :** Bilan quotidien et hebdomadaire des flux, liste des véhicules en dépassement (> 8h), rapport financier exportable en PDF A4 officiel et tickets imprimables.
> 5. **Partage sécurisé des données :** Deux agents affectés à une même zone et l'administrateur peuvent collaborer sur les mêmes tickets, alors qu'un agent d'une autre zone se voit refuser l'accès côté serveur. »

---

## 2. Explication simple de l'architecture MVT

- **M — Modèle (`parking_app/models.py`) :** Représente les données (tables SQLite) et les règles métier (`calculate_bill()`, `get_available_spots()`, `for_user()`).
- **V — Vue (`parking_app/views.py`) :** Reçoit les requêtes HTTP acheminées par `urls.py`, contrôle les droits (`@login_required`, `@admin_required`), valide les formulaires (`forms.py`), interroge les modèles et appelle `log_activity()`.
- **T — Template (`templates/**/*.html`) :** Affiche le résultat HTML à l'utilisateur à l'aide des balises Django (`{{ ... }}`, `{% for %}`, `{% if %}`), mis en forme par Bootstrap 5 et `static/css/custom.css`.

---

## 3. Quarante-deux (42) questions techniques de soutenance et leurs réponses

### Fonctionnement général & Django
1. **Pourquoi avez-vous choisi Django plutôt que Flask ou PHP pur ?**  
   Django fournit nativement l'ORM, le système d'authentification, la protection CSRF, les migrations de base de données, l'interface `/admin/` et l'architecture MVT structurée. *(Fichiers : `bujumbura_parking_project/settings.py`, `requirements.txt`)*
2. **Que se passe-t-il entre le moment où l'agent clique sur « Se connecter » et l'affichage du tableau de bord ?**  
   Le navigateur envoie un `POST` vers `/login/`. `urls.py` route vers `views.login_view`, `UserLoginForm` appelle `authenticate()` qui sollicite `MatriculeOrUsernameBackend`, vérifie le hash PBKDF2 et `is_active`, `login()` crée la session, `log_activity()` trace `CONNEXION`, puis Django redirige (`302`) vers `dashboard`. *(Fichiers : `parking_app/urls.py`, `parking_app/views.py`, `parking_app/backends.py`)*
3. **Quel est le rôle du fichier `bujumbura_parking_project/settings.py` ?**  
   Il centralise toute la configuration : base de données SQLite, `INSTALLED_APPS`, `MIDDLEWARE`, `AUTH_USER_MODEL`, `AUTHENTICATION_BACKENDS`, fuseau horaire `Africa/Bujumbura`, langues (`fr`, `rn`, `en`) et sécurité des cookies. *(Fichier : `bujumbura_parking_project/settings.py`)*
4. **À quoi sert `context_processors.py` dans votre projet ?**  
   Il injecte automatiquement des variables communes (`APP_NAME`, `CITY_NAME`, `CURRENCY`, `CURRENT_YEAR`) dans tous les templates sans devoir les répéter dans chaque vue. *(Fichier : `parking_app/context_processors.py`)*

### Python & Programmation Orientée Objet (POO)
5. **Où utilisez-vous l'héritage en Python dans ce projet ?**  
   `CustomUser` hérite de `AbstractUser` ; `ParkingZone`, `ParkingTicket`, etc. héritent de `models.Model` ; `UserLoginForm` et les `ModelForm` héritent de `BootstrapFormMixin` (héritage multiple). *(Fichiers : `parking_app/models.py`, `parking_app/forms.py`)*
6. **Quel est le rôle du Mixin `BootstrapFormMixin` ?**  
   Il évite de dupliquer du code en ajoutant automatiquement dans `__init__` les classes CSS Bootstrap (`form-control`, `form-select`, `form-check-input`) à tous les champs de chaque formulaire qui en hérite. *(Fichier : `parking_app/forms.py`)*
7. **À quoi sert la méthode spéciale `__str__()` dans vos modèles ?**  
   Elle définit la représentation textuelle lisible d'un objet Python, utilisée dans Django Admin, dans les listes déroulantes (`<select>`) et dans `target_repr` du journal d'audit. *(Fichier : `parking_app/models.py`)*
8. **Qu'est-ce qu'un décorateur en Python et comment l'utilisez-vous ?**  
   C'est une fonction qui enveloppe une autre fonction pour exécuter un contrôle avant celle-ci. Nous utilisons `@login_required`, `@require_POST` et notre décorateur personnalisé `@admin_required` (qui utilise `@wraps`). *(Fichiers : `parking_app/utils.py`, `parking_app/views.py`)*
9. **Pourquoi utilisez-vous `math.ceil()` dans `calculate_bill()` ?**  
   Parce que la régie facture « par heure entamée » : 1h05 (65 minutes) donnent `math.ceil(65 / 60) = 2` heures facturées après la période de grâce de 15 minutes. *(Fichier : `parking_app/models.py`)*

### Modèles, Relations, Migrations & Base de données
10. **Quelles sont les 6 tables principales de votre base de données ?**  
    `CustomUser`, `ParkingZone`, `VehicleType`, `Tariff`, `ParkingTicket` et `ActivityLog`. *(Fichier : `parking_app/models.py`)*
11. **Expliquez les relations (`ForeignKey`) entre vos modèles.**  
    Un `CustomUser` peut être lié à une `ParkingZone` (`assigned_zone`). Un `Tariff` relie un `VehicleType` et optionnellement une `ParkingZone`. Un `ParkingTicket` référence un `VehicleType`, une `ParkingZone` et trois utilisateurs (`created_by`, `closed_by`, `deactivated_by`). `ActivityLog` référence l'utilisateur acteur (`user`). *(Fichier : `parking_app/models.py`)*
12. **Pourquoi utilisez-vous `on_delete=models.PROTECT` sur `ParkingTicket.zone` et `vehicle_type`, mais `SET_NULL` sur `created_by` ?**  
    `PROTECT` empêche de supprimer une zone ou un type de véhicule qui possède déjà des tickets historiques. `SET_NULL` permet de conserver l'historique financier d'un ticket même si un utilisateur n'est plus rattaché. *(Fichier : `parking_app/models.py`)*
13. **Quelle est la différence entre `makemigrations` et `migrate` ?**  
    `makemigrations` génère un fichier Python décrivant les changements de `models.py` ; `migrate` exécute réellement les requêtes SQL (`CREATE TABLE`, `ALTER TABLE`) sur `db.sqlite3`. *(Dossier : `parking_app/migrations/`)*
14. **Pourquoi `badge_id` dans `CustomUser` a-t-il `null=True` et `unique=True` ?**  
    Parce que plusieurs utilisateurs sans matricule ne peuvent pas partager la chaîne vide `""` si le champ est `unique=True` ; en SQL, plusieurs valeurs `NULL` sont autorisées. `clean_badge_id()` convertit `""` en `None`. *(Fichiers : `parking_app/models.py`, `parking_app/forms.py`)*
15. **Comment garantissez-vous l'unicité du numéro de ticket ?**  
    `ticket_number` possède `unique=True` en base et `generate_ticket_number()` vérifie l'absence de collision avec `ParkingTicket.objects.filter(ticket_number=candidate).exists()` avant de retourner le numéro. *(Fichiers : `parking_app/models.py`, `parking_app/utils.py`)*

### Authentification, Sessions & Permissions (Sécurité)
16. **Comment l'utilisateur peut-il se connecter avec son nom d'utilisateur OU son matricule ?**  
    `MatriculeOrUsernameBackend.authenticate()` recherche l'utilisateur via `Q(username__iexact=identifier) | Q(badge_id__iexact=identifier)`. *(Fichier : `parking_app/backends.py`)*
17. **Comment les mots de passe sont-ils stockés en base ?**  
    Ils ne sont jamais stockés en clair : `set_password()` les hache avec l'algorithme `PBKDF2-SHA256` et un sel aléatoire. *(Fichiers : `parking_app/forms.py`, `db.sqlite3`)*
18. **Pourquoi la page de connexion affiche-t-elle le même message d'erreur pour un mauvais mot de passe et pour un compte désactivé ?**  
    Pour éviter l'énumération des comptes : un attaquant ne doit pas pouvoir deviner si un identifiant existe ou est simplement désactivé. *(Fichiers : `parking_app/forms.py`, `parking_app/views.py`)*
19. **Comment empêchez-vous un agent de voir les tickets d'une autre zone en tapant l'URL `/tickets/15/` ?**  
    Toutes les vues tickets utilisent `ParkingTicket.objects.for_user(request.user)` dans `get_object_or_404(...)`. Comme `for_user()` filtre par `zone=user.assigned_zone`, un ticket d'une autre zone renvoie `404 Not Found`. *(Fichiers : `parking_app/models.py`, `parking_app/views.py`)*
20. **Quelles vérifications sont faites uniquement côté serveur (et pas seulement en HTML) ?**  
    Les décorateurs `@admin_required`, `@login_required`, `@require_POST`, le forçage `ticket.zone = user.assigned_zone` dans `ticket_entry`, le contrôle `amount_paid >= expected_due` dans `ticket_checkout` et le contrôle `403` dans `api_dashboard_chart_data`. *(Fichier : `parking_app/views.py`)*
21. **Pourquoi la déconnexion et l'activation/désactivation d'utilisateurs et de zones exigent-elles une requête `POST` ?**  
    Pour protéger contre les attaques CSRF par simple lien ou balise `<img>` en `GET`. Le formulaire HTML envoie un `POST` avec `{% csrf_token %}`. *(Fichiers : `parking_app/views.py`, `_sidebar_nav.html`, `user_list.html`, `zone_list.html`)*
22. **Comment fonctionne la protection CSRF dans Django ?**  
    `CsrfViewMiddleware` vérifie sur chaque `POST` la présence d'un jeton secret généré par `{% csrf_token %}` correspondant au cookie CSRF du client. *(Fichiers : `bujumbura_parking_project/settings.py`, templates de formulaires)*
23. **Comment gérez-vous la session et son expiration ?**  
    Django stocke l'ID de session dans un cookie `HttpOnly` (`SESSION_COOKIE_HTTPONLY = True`, `SameSite = 'Lax'`) valable 8 heures (`SESSION_COOKIE_AGE = 28800`), puis `logout()` détruit la session côté serveur. *(Fichiers : `bujumbura_parking_project/settings.py`, `parking_app/views.py`)*

### CRUD, Partage des données & Audit Trail
24. **Comment le partage des données entre utilisateurs autorisés fonctionne-t-il ?**  
    Le scoping porte sur la **zone** (`zone=user.assigned_zone`) et non sur `created_by`. Ainsi, un ticket enregistré par un agent A dans Rohero est visible et encaissable par un agent B affecté à Rohero et par l'administrateur, mais bloqué pour un agent du Centre-Ville. *(Fichiers : `parking_app/models.py`, `parking_app/tests.py`)*
25. **Quelle est la différence entre la désactivation logique d'un ticket et sa suppression définitive ?**  
    La désactivation (`ticket_deactivate`) passe `is_active=False`, `status='ANNULE'` et enregistre le motif obligatoire tout en libérant la place, accessible aux agents de la zone. La suppression (`ticket_delete`) supprime la ligne en base (`ticket.delete()`) et est réservée à l'administrateur. *(Fichier : `parking_app/views.py`)*
26. **Comment empêchez-vous qu'un même véhicule entre deux fois sans être sorti ?**  
    `TicketEntryForm.clean_plate_number()` vérifie s'il existe déjà un `ParkingTicket` actif avec `status='EN_COURS'` pour cette plaque normalisée en majuscules. *(Fichier : `parking_app/forms.py`)*
27. **Comment fonctionne l'historique des activités (`ActivityLog`) ?**  
    Chaque action critique appelle `log_activity(request, action, target_model, target_id, target_repr, details)`, qui récupère l'utilisateur connecté, l'IP réelle via `get_client_ip()` et enregistre l'horodatage automatique. *(Fichiers : `parking_app/utils.py`, `parking_app/models.py`)*
28. **Un utilisateur ordinaire peut-il modifier ou supprimer une trace dans l'historique ?**  
    Non. La vue `audit_log_list` est protégée par `@admin_required`, aucune URL de modification/suppression n'existe pour `ActivityLog`, et `ActivityLogAdmin` interdit l'ajout, la modification et la suppression. *(Fichiers : `parking_app/views.py`, `parking_app/admin.py`)*
29. **Comment tracez-vous les changements de permissions d'un utilisateur ?**  
    Dans `user_edit`, la vue compare l'état avant et après enregistrement (`role`, `assigned_zone`, `is_active`, `badge_id`, réinitialisation mot de passe) et écrit le détail exact dans `ActivityLog.details`. *(Fichier : `parking_app/views.py`)*

### Vues, Templates, URL & Formulaires
30. **Pourquoi utiliser `get_object_or_404()` au lieu de `Model.objects.get()` ?**  
    Si l'objet n'existe pas ou est hors du périmètre `for_user()`, `get_object_or_404()` renvoie proprement une page HTTP `404` au lieu de provoquer une exception `DoesNotExist` (erreur `500`). *(Fichier : `parking_app/views.py`)*
31. **À quoi sert `{% extends 'base.html' %}` et `{% block content %}` ?**  
    C'est l'héritage de templates : `base.html` définit la structure commune (menu, barre supérieure, messages, scripts) et chaque page ne remplit que le bloc spécifique `content` ou `extra_js`. *(Fichiers : `templates/base.html`, `templates/parking_app/*.html`)*
32. **Pourquoi avoir mis le menu de navigation dans `_sidebar_nav.html` ?**  
    Pour éviter de dupliquer les liens entre la barre latérale desktop et le menu offcanvas mobile : une seule modification dans `_sidebar_nav.html` met à jour les deux menus. *(Fichiers : `templates/parking_app/partials/_sidebar_nav.html`, `templates/base.html`)*
33. **À quoi sert `Paginator` dans `ticket_list` et `audit_log_list` ?**  
    Il découpe les résultats en pages (15 tickets ou 25 logs par page) afin d'éviter de charger des milliers de lignes d'un coup et de garder la page rapide. *(Fichier : `parking_app/views.py`)*
34. **Comment évitez-vous les injections XSS dans vos templates ?**  
    Django échappe automatiquement toutes les variables `{{ ... }}` en HTML par défaut, et dans le JavaScript inline nous utilisons `|escapejs` sur les chaînes dynamiques. *(Fichiers : `templates/parking_app/dashboard.html`, `ticket_checkout.html`)*

### Rapports, Impression & Frontend (HTML/CSS/JS)
35. **Comment fonctionnent l'impression papier et la génération PDF ?**  
    Pour l'impression navigateur (`window.print()`), les règles `@media print` de `custom.css` masquent menus, boutons et filtres et affichent les blocs `d-print-block`. Pour les PDF téléchargeables, `utils.py` utilise la bibliothèque `ReportLab` (`SimpleDocTemplate`, `Table`, `Paragraph`). *(Fichiers : `static/css/custom.css`, `parking_app/utils.py`)*
36. **Comment fonctionnent les graphiques du tableau de bord administrateur ?**  
    La vue `dashboard` prépare les tableaux Python (recettes et entrées des 7 derniers jours, taux d'occupation par zone), les sérialise avec `json.dumps()` et `Chart.js` les trace dans les `<canvas>` `revenueFlowChart` et `zoneOccupancyChart`. *(Fichiers : `parking_app/views.py`, `templates/parking_app/dashboard.html`)*
37. **Comment avez-vous assuré la cohérence des couleurs et le responsive design ?**  
    Toutes les couleurs sont centralisées en variables CSS dans `:root` (`--bjm-navy`, `--bjm-white`, gris neutres) dans `custom.css`. Sur mobile, Bootstrap masque la sidebar, affiche `.mobile-bottom-bar` et `.table-mobile-cards` transforme les tableaux en cartes. *(Fichiers : `static/css/custom.css`, `static/js/agent-ux.js`)*
38. **Quel est le rôle de `agent-ux.js` ?**  
    Il améliore l'expérience terrain : mise en majuscules immédiate des plaques, calculateur de monnaie à rendre en BIF, remplissage des `data-label` mobiles, bouton afficher/masquer le mot de passe et prévention du double clic à l'envoi des formulaires. *(Fichier : `static/js/agent-ux.js`)*
39. **Pourquoi vérifiez-vous aussi les validations côté serveur si `agent-ux.js` valide déjà côté client ?**  
    Parce qu'un utilisateur malveillant peut désactiver JavaScript ou envoyer une requête `POST` directe (via `curl` ou DevTools). La sécurité réelle repose toujours sur le serveur (`forms.py` et `views.py`). *(Fichiers : `parking_app/forms.py`, `parking_app/views.py`)*
40. **Comment gérez-vous le calcul de l'amende d'infraction de 50 000 BIF ?**  
    En cochant l'interrupteur sur `ticket_checkout`, JavaScript met à jour l'aperçu, mais lors du `POST`, `views.ticket_checkout` recalcule `expected_due = base_fee + ParkingTicket.INFRACTION_PENALTY_BIF` côté serveur et rejette tout paiement inférieur. *(Fichiers : `parking_app/views.py`, `templates/parking_app/tickets/ticket_checkout.html`)*
41. **Comment avez-vous testé votre application ?**  
    Par une suite de 21 tests automatisés dans `parking_app/tests.py` (`python manage.py test`), les vérifications Django (`manage.py check`), la validation syntaxique JS (`node --check`) et des tests manuels en navigateur. *(Fichier : `parking_app/tests.py`)*
42. **Comment fonctionne la vue `report_violations` pour détecter les dépassements ?**  
    Elle filtre les tickets actifs encore en stationnement dont l'heure d'entrée est antérieure à `now - timedelta(hours=threshold_hours)` (8 heures par défaut) ou marqués `has_infraction=True`, dans le périmètre `for_user()` de l'utilisateur. *(Fichier : `parking_app/views.py`)*

---

## 4. Simulation d'examen pratique (sans solution immédiate)

Réalisez ces 5 consignes chronométrées (30 minutes maximum) **sans regarder Document 2** pour tester votre autonomie avant l'examen :

1. **Consigne 1 (Visuel CSS — 4 min) :** Modifiez la couleur principale de l'application (`--bjm-navy`) pour passer à un bleu pétrole foncé (`#0B3B5B`) et vérifiez que la sidebar, les boutons et les cartes changent uniformément.
2. **Consigne 2 (HTML / Tableau — 5 min) :** Sur la page de la liste des tickets (`/tickets/`), ajoutez une colonne affichant l'agent ayant clôturé le ticket (`closed_by`), en veillant à ne pas casser l'affichage mobile ni la ligne « aucun ticket ».
3. **Consigne 3 (Formulaire & Validation — 7 min) :** Empêchez un administrateur ou agent d'enregistrer une entrée si le numéro de plaque contient uniquement des chiffres (ex. `12345`) : la plaque doit contenir au moins une lettre.
4. **Consigne 4 (Permission & Vue — 7 min) :** Interdisez aux agents de consulter la liste des tarifs (`/tariffs/`) en réservant cette vue aux administrateurs uniquement, puis testez la redirection avec `agent_rohero` et l'accès `200` avec `admin`.
5. **Consigne 5 (Audit & Modèle — 7 min) :** Modifiez l'amende forfaitaire officielle de `50 000 BIF` à `25 000 BIF` dans le modèle, vérifiez que le checkout et le message affiché appliquent bien `25 000 BIF`, puis lancez `python manage.py test` pour observer quel test existant échoue et pourquoi.

### Grille d'auto-vérification après la simulation
- [ ] J'ai modifié uniquement les fichiers nécessaires sans casser les imports.
- [ ] J'ai vidé le cache navigateur (`Ctrl + Shift + R`) pour les tests CSS/JS.
- [ ] J'ai testé à la fois avec un compte `ADMIN` et un compte `AGENT`.
- [ ] J'ai vérifié l'enregistrement créé dans `ActivityLog` (`/audit/`).
- [ ] J'ai exécuté `.venv/bin/python manage.py check` et `.venv/bin/python manage.py test`.
