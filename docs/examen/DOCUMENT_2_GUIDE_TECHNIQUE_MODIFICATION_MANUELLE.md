# DOCUMENT 2 — GUIDE TECHNIQUE DE COMPRÉHENSION ET DE MODIFICATION MANUELLE DU CODE SOURCE – PROJET D'EXAMEN PYTHON DJANGO

**Application :** Régie des Parkings Publics — Mairie de Bujumbura (`bujumbura_parking_project` / `parking_app`)  
**Public cible :** Étudiant BAC 2 Génie Logiciel — Préparation à l'examen pratique et à la soutenance

---

## Chapitre 1 : Architecture du projet

### 1.1 Structure générale des dossiers

```text
gestion-parking/
├── bujumbura_parking_project/     # Cœur de configuration du projet Django
│   ├── settings.py                # Paramètres globaux (BDD, Auth, i18n, Sécurité)
│   ├── urls.py                    # Point d'entrée principal des URL
│   ├── wsgi.py / asgi.py          # Points d'entrée serveur web
├── parking_app/                   # Application métier unique du parking
│   ├── models.py                  # Tables de la base de données + logique métier
│   ├── backends.py                # Connexion par identifiant OU matricule
│   ├── forms.py                   # Formulaires et validations côté serveur
│   ├── views.py                   # Contrôleurs (traitement des requêtes HTTP)
│   ├── urls.py                    # Routes web et API de parking_app
│   ├── utils.py                   # Décorateurs RBAC, Audit Trail, génération PDF
│   ├── context_processors.py      # Variables injectées dans tous les templates
│   ├── admin.py                   # Configuration de l'interface /admin/
│   ├── tests.py                   # 21 tests automatisés
│   ├── migrations/                # Historique des évolutions du schéma SQLite
│   └── management/commands/seed_parking_data.py  # Script de peuplement initial
├── templates/                     # Pages HTML (moteur Django Templates)
│   ├── base.html                  # Gabarit maître (sidebar, topbar, messages, JS)
│   └── parking_app/               # Templates par module + partials/
├── static/                        # Fichiers statiques servis au navigateur
│   ├── css/custom.css             # Charte graphique (Bleu foncé #0F294A / Blanc / Gris)
│   └── js/agent-ux.js             # Interactions JS (plaques, monnaie, mots de passe)
├── locale/                        # Traductions i18n (fr, rn, en)
├── db.sqlite3                     # Base de données SQLite locale
├── manage.py                      # Outil CLI Django
└── requirements.txt               # Dépendances Python
```

### 1.2 Relations entre les composants (Architecture MVT)

Django suit le modèle **MVT (Modèle – Vue – Template)** :
- **Modèle (`parking_app/models.py`) :** Définit les tables (`CustomUser`, `ParkingZone`, `VehicleType`, `Tariff`, `ParkingTicket`, `ActivityLog`) et encapsule les calculs métier (`calculate_bill`, `get_available_spots`, `for_user`).
- **Vue (`parking_app/views.py`) :** Reçoit la requête HTTP, vérifie les permissions (`@login_required`, `@admin_required`), lit/écrit via l'ORM Django, journalise dans `ActivityLog` et renvoie soit un HTML rendu (`render`), soit une redirection (`redirect`), soit un PDF (`HttpResponse`) ou du JSON (`JsonResponse`).
- **Template (`templates/*.html`) :** Génère le HTML final à partir du contexte Python (`{{ variable }}`, `{% if %}`, `{% for %}`), stylé par Bootstrap 5 + `static/css/custom.css`.

### 1.3 Trajet complet d'une donnée (exemple : enregistrement d'une entrée)

1. L'utilisateur remplit le formulaire dans le navigateur sur `/tickets/entry/` (`templates/parking_app/tickets/ticket_entry.html`).
2. Lors de la soumission (`POST`), `static/js/agent-ux.js` met la plaque en majuscules et affiche le bouton en état de chargement.
3. Le routeur `bujumbura_parking_project/urls.py` délègue à `parking_app/urls.py` (ligne 15), qui appelle `views.ticket_entry` (`parking_app/views.py`, ligne 466).
4. `views.ticket_entry` vérifie l'authentification (`@login_required`), instancie `TicketEntryForm(request.POST, user=user)` (`parking_app/forms.py`, ligne 183).
5. `TicketEntryForm` valide côté serveur que la plaque contient ≥ 3 caractères, qu'aucun ticket actif (`EN_COURS`) n'existe déjà pour cette plaque, que la zone est active et qu'il reste au moins 1 place libre.
6. La vue génère le numéro unique (`utils.generate_ticket_number()`), force `ticket.zone = user.assigned_zone` pour un agent, sauvegarde en base via `ticket.save()` (SQL `INSERT INTO parking_app_parkingticket`), puis enregistre l'audit via `utils.log_activity()`.
7. La vue redirige vers `/tickets/<id>/` (`ticket_detail`), qui lit l'enregistrement dans SQLite et affiche le HTML au navigateur.

---

## Chapitre 2 : Guide fichier par fichier

| Fichier | Rôle | Sections / Symboles clés | Dépendances | Ce que vous pouvez modifier / Précautions |
| :--- | :--- | :--- | :--- | :--- |
| `bujumbura_parking_project/settings.py` | Configuration centrale Django | `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `INSTALLED_APPS`, `DATABASES`, `AUTH_USER_MODEL`, `AUTHENTICATION_BACKENDS`, `AUTH_PASSWORD_VALIDATORS`, `LANGUAGES`, `TIME_ZONE`, `STATICFILES_DIRS` | Variables d'env, `parking_app` | Modifier `LANGUAGE_CODE`, `SESSION_COOKIE_AGE`, `ALLOWED_HOSTS`. **Précaution :** ne jamais casser `AUTH_USER_MODEL = 'parking_app.CustomUser'`. |
| `bujumbura_parking_project/urls.py` | Routage racine | `urlpatterns` (`/admin/`, `/i18n/`, `'' -> parking_app.urls`) | `parking_app/urls.py` | Ajouter une app ou changer `admin.site.site_header`. |
| `parking_app/models.py` | Modèles ORM & règles métier | `CustomUser`, `ParkingZone`, `VehicleType`, `Tariff`, `ParkingTicketQuerySet`, `ParkingTicketManager`, `ParkingTicket`, `ActivityLog` | `django.db.models`, `AbstractUser` | Ajouter un champ ou une méthode de calcul. **Précaution :** toute modification de champ exige `makemigrations` + `migrate`. |
| `parking_app/backends.py` | Authentification personnalisée | `MatriculeOrUsernameBackend.authenticate()` | `CustomUser` | Modifier les champs acceptés au login. **Précaution :** conserver `self.user_can_authenticate(user)` pour bloquer les comptes inactifs. |
| `parking_app/forms.py` | Formulaires & validations | `BootstrapFormMixin`, `UserLoginForm`, `CustomUserCreationForm`, `CustomUserUpdateForm`, `ParkingZoneForm`, `VehicleTypeForm`, `TariffForm`, `TicketEntryForm`, `TicketCheckoutForm`, `TicketDeactivateForm`, `TicketFilterForm` | `parking_app/models.py` | Ajouter un champ dans `Meta.fields`, modifier un placeholder, ajouter une validation `clean_<champ>()`. |
| `parking_app/views.py` | Contrôleurs métier | `get_scoped_tickets`, `get_scoped_zones`, `login_view`, `logout_view`, `profile_view`, `dashboard`, `ticket_*`, `zone_*`, `tariff_*`, `vehicle_type_*`, `user_*`, `audit_log_list`, `report_*`, `api_dashboard_chart_data` | `models.py`, `forms.py`, `utils.py`, templates | Ajouter une vue, modifier une requête ORM, changer un message `messages.*`, ajuster les permissions. **Précaution :** toujours conserver `@login_required` / `@admin_required` et `for_user()`. |
| `parking_app/urls.py` | Routes de l'application | `urlpatterns` (25 routes nommées) | `parking_app/views.py` | Ajouter un `path('...', views.ma_vue, name='mon_nom')`. **Précaution :** ne pas renommer un `name=` sans mettre à jour les `{% url %}` et `redirect()`. |
| `parking_app/utils.py` | Utilitaires transverses | `get_client_ip`, `log_activity`, `generate_ticket_number`, `admin_required`, `agent_or_admin_required`, `generate_ticket_pdf`, `generate_financial_report_pdf` | `ActivityLog`, `ParkingTicket`, `reportlab` | Ajuster la mise en page PDF ou créer un nouveau décorateur. |
| `parking_app/admin.py` | Interface `/admin/` | `CustomUserAdmin`, `ParkingZoneAdmin`, `VehicleTypeAdmin`, `TariffAdmin`, `ParkingTicketAdmin`, `ActivityLogAdmin` | `models.py`, `django.contrib.admin` | Ajouter des colonnes `list_display` ou filtres `list_filter`. **Précaution :** garder `ActivityLogAdmin` en lecture seule. |
| `parking_app/context_processors.py` | Contexte global templates | `parking_context(request)` (`APP_NAME`, `CITY_NAME`, `CURRENCY`, places globales) | `settings.TEMPLATES`, `ParkingZone`, `ParkingTicket` | Changer le nom affiché ou la devise globale. |
| `static/css/custom.css` | Design System complet | Variables `:root`, `.login-*`, `.sidebar*`, `.top-navbar`, `.btn*`, `.bjm-badge*`, `.stat-card`, `.table*`, `@media print` | Chargé par `base.html` et `login.html` | Modifier couleurs, polices, bordures, ombres, espacements, responsive. |
| `static/js/agent-ux.js` | Scripts UX client | `initPlateInputs`, `initChangeCalculator`, `initMobileTableLabels`, `initPasswordToggles`, `initFormSubmitLoading` | Chargé par `base.html` et `login.html` | Modifier comportements interactifs (monnaie, plaques, confirmations). |
| `templates/base.html` & `_sidebar_nav.html` | Gabarit principal & menu | Sidebar desktop, offcanvas mobile, topbar, sélecteur langue, messages flash, barre mobile basse | `custom.css`, `agent-ux.js`, `parking_context` | Ajouter/renommer un lien de menu, changer le footer ou la topbar. |

---

## Chapitre 3 : Guide section par section des fichiers clés

### 3.1 `bujumbura_parking_project/settings.py`
- **Lignes 14–25 (Sécurité & Hôtes) :** Lit `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` et `DJANGO_ALLOWED_HOSTS` depuis `os.environ` avec valeurs de repli pour le développement local (`127.0.0.1`, `localhost`, `testserver`).
- **Lignes 80–97 (Authentification) :**
  ```python
  AUTH_USER_MODEL = 'parking_app.CustomUser'
  AUTHENTICATION_BACKENDS = [
      'parking_app.backends.MatriculeOrUsernameBackend',
  ]
  ```
  Indique à Django d'utiliser `CustomUser` au lieu de `auth.User` et notre backend personnalisé pour l'authentification.
- **Lignes 132–149 (Sessions & En-têtes) :** Active `SESSION_COOKIE_HTTPONLY = True`, `CSRF_COOKIE_HTTPONLY = True`, `X_FRAME_OPTIONS = 'DENY'` et `SESSION_COOKIE_AGE = 28800` (8h).

### 3.2 `parking_app/models.py`
- **Lignes 7–68 (`CustomUser`) :** Étend `AbstractUser` avec `role` (`ADMIN`/`AGENT`), `phone`, `badge_id` (unique, nullable), `assigned_zone` (FK vers `ParkingZone`). Les méthodes `is_admin_user()` (ligne 50) et `is_agent_user()` (ligne 54) centralisent les contrôles de rôle.
- **Lignes 71–133 (`ParkingZone`) :** Calcule dynamiquement `get_occupied_spots()` (compte les tickets `EN_COURS` actifs), `get_available_spots()` et `get_occupancy_rate()`.
- **Lignes 236–254 (`ParkingTicketQuerySet` & `ParkingTicketManager`) :**
  ```python
  def for_user(self, user):
      if not user or not user.is_authenticated:
          return self.none()
      if user.is_admin_user():
          return self
      if user.assigned_zone:
          return self.filter(zone=user.assigned_zone)
      return self.none()
  ```
  **Conséquence d'une modification :** Toute erreur ici briserait l'isolation des données entre agents de zones différentes.
- **Lignes 441–483 (`ParkingTicket.calculate_bill`) :** Calcule la durée en minutes, applique la période de grâce (15 min par défaut), facture à l'heure entamée (`math.ceil`) et plafonne par tranche de 24h avec `default_daily_rate`.
- **Lignes 531–622 (`ActivityLog`) :** Table d'audit enregistrant `user`, `action`, `target_model`, `target_id`, `target_repr`, `details`, `ip_address`, `timestamp`.

### 3.3 `parking_app/views.py`
- **Lignes 33–59 (`get_scoped_tickets`, `get_scoped_zones`) :** Helpers réutilisables pour filtrer tickets et zones selon le rôle.
- **Lignes 67–128 (`login_view`, `logout_view`) :** `login_view` valide `UserLoginForm`, ouvre la session (`login`), trace `CONNEXION` et redirige de façon sécurisée (`url_has_allowed_host_and_scheme`). `logout_view` impose `@require_POST`, trace `DECONNEXION` et détruit la session.
- **Lignes 182–413 (`dashboard`) :** Sépare nettement la branche `if user.is_admin_user():` (toutes zones + recettes + séries JSON pour `Chart.js`) de la branche `else:` (agent strictement limité à `user.assigned_zone`).
- **Lignes 420–731 (Module Tickets) :** `ticket_list` (recherche paginée à 15/page), `ticket_entry`, `ticket_checkout` (vérification `amount_paid >= expected_due`, ajout amende `50 000 BIF`), `ticket_detail`, `ticket_print`, `ticket_pdf`, `ticket_deactivate`, `ticket_delete` (`@admin_required`).
- **Lignes 738–1150 (Zones, Tarifs, Utilisateurs, Audit) :** CRUD complet et `audit_log_list` protégé par `@admin_required`.
- **Lignes 1190–1491 (Rapports & API JSON) :** `_parse_iso_date`, `report_daily_traffic` (avec `weekly_summary`), `report_financial` (avec `?export=pdf`), `report_violations` (`?hours=`), `api_dashboard_chart_data` (`403` si non-admin).

### 3.4 `static/css/custom.css`
- **Lignes 9–44 (`:root`) :** Définit tous les *design tokens* (`--bjm-navy: #0F294A`, `--bjm-white: #FFFFFF`, `--bjm-bg: #F8FAFC`, `--bjm-border`, `--bjm-text`, etc.).
- **Lignes 87–152 (`.login-*`) :** Mise en page centrée de la page de connexion.
- **Lignes 171–385 (`.sidebar`, `.top-navbar`, `.mobile-bottom-bar`) :** Structure fixe gauche sur desktop, barre supérieure collante et barre tactile mobile sous `992px`.
- **Lignes 390–483 (`.btn*`) :** Style uniforme des boutons (`btn-primary`, `btn-outline-primary`, `btn-outline-secondary`).
- **Lignes 487–600 (`.bjm-badge*`, `.alert*`, `.card`, `.stat-card`) :** Badges, alertes accessibles et cartes KPI.
- **Lignes 635–717 (`.table*`, `.table-mobile-cards`) :** Transformation des tableaux en cartes empilées sous `767.98px` via `td::before { content: attr(data-label); }`.
- **Lignes 817–851 (`@media print`) :** Masque la navigation, les boutons et les filtres lors de l'impression papier/PDF navigateur.

### 3.5 `static/js/agent-ux.js`
- **Lignes 6–14 :** Point d'entrée `DOMContentLoaded` appelant les 5 fonctions d'initialisation.
- **Lignes 20–71 (`initPlateInputs`) :** Passage automatique en majuscules et validation temps réel (`>= 3` caractères) sur `input[name="plate_number"]`.
- **Lignes 76–128 (`initChangeCalculator`) :** Écoute `input` sur `#id_amount_paid` et l'événement personnalisé `bjmBillingUpdated` pour calculer la monnaie à rendre par rapport à `[data-amount-due]`.
- **Lignes 133–150 (`initMobileTableLabels`) :** Remplit automatiquement `data-label` sur chaque `<td>` à partir des `<th>`.
- **Lignes 155–175 (`initPasswordToggles`) :** Bascule `type="password"` / `type="text"` sur les boutons `[data-toggle-password]`.
- **Lignes 180–196 (`initFormSubmitLoading`) :** Désactive le bouton `submit` des formulaires `POST` (sauf `[data-no-loading]`) pendant l'envoi.

---

## Chapitre 4 : Guide des modifications probables pendant l'examen

### A. Modifications visuelles (Design Tokens dans `static/css/custom.css`)

#### A.1 Changer la couleur de fond générale
1. **Objectif :** Modifier la couleur d'arrière-plan de toutes les pages connectées.
2. **Fichier :** `static/css/custom.css` — **Section :** `:root` (lignes 18 et 41).
3. **Code actuel :**
```css
  --bjm-bg: #F8FAFC;
  --bs-body-bg: #F8FAFC;
```
4. **Code à obtenir (ex. gris plus soutenu `#E5E7EB`) :**
```css
  --bjm-bg: #E5E7EB;
  --bs-body-bg: #E5E7EB;
```
5. **Explication :** `body` (ligne 57) utilise `background-color: var(--bjm-bg)`. Modifier `--bjm-bg` met à jour toutes les pages instantanément.
6. **Autres fichiers :** Pour la page de connexion, modifier aussi `.login-page` (ligne 89).
7. **Test :** Recharger avec `Ctrl + Shift + R` (vider le cache navigateur).
8. **Erreur possible :** Ne pas voir le changement à cause du cache CSS du navigateur -> toujours forcer le rechargement (`Ctrl + Shift + R`).

#### A.2 Changer la couleur du menu (Sidebar)
1. **Objectif :** Changer la couleur de la barre latérale gauche et du menu mobile.
2. **Fichier :** `static/css/custom.css` — **Section :** `:root` (ligne 11) ou `.sidebar` / `.mobile-offcanvas-sidebar` (lignes 171–197).
3. **Code actuel :**
```css
.sidebar {
  width: var(--bjm-sidebar-width);
  background-color: var(--bjm-navy);
```
4. **Code à obtenir (ex. gris anthracite `#1E293B`) :**
```css
.sidebar {
  width: var(--bjm-sidebar-width);
  background-color: #1E293B;
```
5. **Explication :** `.sidebar` contrôle le menu desktop et `.mobile-offcanvas-sidebar` (ligne 195) le menu mobile.
6. **Autres fichiers :** Aucun (ou modifier `--bjm-navy` ligne 11 pour tout harmoniser).
7. **Test :** Vérifier desktop et largeur mobile (`F12` -> mode responsive).

#### A.3 Changer la couleur des boutons
1. **Objectif :** Modifier l'apparence des boutons principaux (`.btn-primary`) et secondaires (`.btn-outline-primary`).
2. **Fichier :** `static/css/custom.css` — **Section 4** (lignes 411–442).
3. **Code actuel :**
```css
.btn-primary,
.btn-cta-entry,
.btn-cta-search {
  background-color: var(--bjm-navy) !important;
  border-color: var(--bjm-navy) !important;
  color: var(--bjm-white) !important;
}
```
4. **Code à obtenir (ex. bleu roi `#1D4ED8`) :**
```css
.btn-primary,
.btn-cta-entry,
.btn-cta-search {
  background-color: #1D4ED8 !important;
  border-color: #1D4ED8 !important;
  color: #FFFFFF !important;
}
```
5. **Explication :** Penser aussi à `.btn-primary:hover` (lignes 419–426) pour que le survol reste cohérent.
6. **Test :** Survoler et cliquer sur les boutons *Nouvelle Entrée* et *Filtrer*.

#### A.4 Changer les couleurs des tableaux
1. **Objectif :** Modifier l'en-tête et la couleur de survol des lignes des tableaux.
2. **Fichier :** `static/css/custom.css` — **Section 7** (lignes 648–667).
3. **Code actuel :**
```css
.table th {
  ...
  color: var(--bjm-text-secondary);
  background-color: var(--bjm-surface-muted);
```
4. **Code à obtenir :**
```css
.table th {
  ...
  color: #FFFFFF;
  background-color: var(--bjm-navy);
```
5. **Explication :** `.table th` cible tous les en-têtes `<th>` de l'application (`ticket_list`, `dashboard`, `user_list`, `audit_list`, rapports).
6. **Test :** Ouvrir `/tickets/` et vérifier la lisibilité du texte sur l'en-tête.

#### A.5 Modifier les couleurs des cartes
1. **Objectif :** Changer le fond ou l'accentuation des cartes `.card` et `.stat-card`.
2. **Fichier :** `static/css/custom.css` — **Section 6** (lignes 549–571).
3. **Code actuel :**
```css
.card {
  border: 1px solid var(--bjm-border);
  border-radius: var(--bjm-radius-lg);
  box-shadow: var(--bjm-shadow-sm);
  background-color: var(--bjm-white);
}
```
4. **Code à obtenir (ex. bordure gauche plus épaisse et fond teinté) :**
```css
.stat-card {
  border-left: 6px solid var(--bjm-navy) !important;
  background-color: var(--bjm-navy-tint);
}
```
5. **Test :** Observer les 4 cartes KPI sur `/`.

#### A.6 Modifier les bordures
1. **Fichier :** `static/css/custom.css` — **Lignes 21–22** (`--bjm-border`, `--bjm-border-strong`) et **lignes 29–31** (`--bjm-radius-*`).
2. **Code actuel :** `--bjm-border: #E2E8F0; --bjm-radius-lg: 0.75rem;`
3. **Code à obtenir :** `--bjm-border: #94A3B8; --bjm-radius-lg: 0.25rem;`
4. **Test :** Vérifier cartes, formulaires et tableaux.

#### A.7 Modifier les ombres
1. **Fichier :** `static/css/custom.css` — **Lignes 32–34**.
2. **Code actuel :** `--bjm-shadow-sm: 0 1px 2px rgba(15, 41, 74, 0.05);`
3. **Code à obtenir (ombre plus prononcée) :** `--bjm-shadow-sm: 0 4px 12px rgba(15, 41, 74, 0.12);`
4. **Test :** Vérifier les cartes `.card` et `.top-navbar`.

#### A.8 Modifier les polices
1. **Fichier :** `static/css/custom.css` — **Ligne 56**.
2. **Code actuel :** `font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, BlinkMacSystemFont, Roboto, sans-serif;`
3. **Code à obtenir :** `font-family: 'Roboto', 'Arial', sans-serif;`
4. **Test :** Inspecter le rendu dans DevTools (`F12` -> Computed -> `font-family`).

#### A.9 Modifier la taille des textes
1. **Fichier :** `static/css/custom.css` — **Ligne 55** (`body`), **ligne 595** (`.stat-card .stat-value`) et **ligne 649** (`.table th`).
2. **Code actuel :** `.stat-card .stat-value { font-size: 1.65rem; ... }`
3. **Code à obtenir :** `.stat-card .stat-value { font-size: 2rem; ... }`
4. **Test :** Vérifier que le texte ne déborde pas sur mobile (`375px`).

#### A.10 Modifier les espacements
1. **Fichier :** `static/css/custom.css` — **Lignes 311–323** (`.content-body`) et **lignes 660–663** (`.table td`).
2. **Code actuel :** `.content-body { padding: 1.5rem; flex-grow: 1; }`
3. **Code à obtenir :** `.content-body { padding: 2rem; flex-grow: 1; }`
4. **Test :** Vérifier les marges intérieures de la zone principale.

#### A.11 Modifier les dispositions des éléments
1. **Fichier :** `templates/parking_app/dashboard.html` (grille Bootstrap `row` / `col-*`, lignes 38–98) ou `static/css/custom.css` (`.app-wrapper`, ligne 157).
2. **Exemple :** Passer de 4 cartes par ligne (`col-xl-3`) à 2 cartes par ligne (`col-xl-6`) dans `dashboard.html`.
3. **Test :** Recharger `/` en plein écran (`>= 1200px`).

#### A.12 Modifier la largeur et la hauteur des composants
1. **Fichier :** `static/css/custom.css` — **Ligne 28** (`--bjm-sidebar-width: 264px;`), **ligne 397** (`.btn { min-height: 40px; }`), **ligne 735** (`.form-control { min-height: 44px; }`).
2. **Code à obtenir (ex. sidebar plus large) :** `--bjm-sidebar-width: 300px;`
3. **Test :** Vérifier le menu latéral sur desktop et l'offcanvas sur mobile.

#### A.13 Adapter l'interface aux téléphones
1. **Fichier :** `static/css/custom.css` — **Lignes 316–340** (`@media (max-width: 991.98px)`) et **lignes 669–717** (`@media (max-width: 767.98px)`).
2. **Explication :** Sous `992px`, `.sidebar` est masquée (`d-none d-lg-block` dans `base.html`) et remplacée par `.mobile-bottom-bar` et `#mobileSidebar`. Sous `768px`, `.table-mobile-cards` passe chaque `<tr>` en carte verticale.
3. **Test :** Ouvrir Chrome DevTools (`F12`) -> Toggle Device Toolbar (`375x812`).

---

### B. Modifications HTML

#### B.1 Ajouter un bouton
- **Fichier :** `templates/parking_app/tickets/ticket_list.html` (lignes 15–20).
- **Code actuel :**
```html
    <div class="d-flex gap-2 w-100 w-md-auto">
        <a href="{% url 'ticket_entry' %}" class="btn btn-primary btn-touch flex-grow-1 flex-md-grow-0">
            <i class="fa-solid fa-circle-plus" aria-hidden="true"></i>
            <span>{% trans "Nouvelle Entrée" %}</span>
        </a>
    </div>
```
- **Code à obtenir (ex. bouton vers le rapport trafic) :**
```html
    <div class="d-flex gap-2 w-100 w-md-auto">
        <a href="{% url 'report_daily_traffic' %}" class="btn btn-outline-primary btn-touch">
            <i class="fa-solid fa-chart-line" aria-hidden="true"></i>
            <span>{% trans "Bilan Trafic" %}</span>
        </a>
        <a href="{% url 'ticket_entry' %}" class="btn btn-primary btn-touch flex-grow-1 flex-md-grow-0">
            <i class="fa-solid fa-circle-plus" aria-hidden="true"></i>
            <span>{% trans "Nouvelle Entrée" %}</span>
        </a>
    </div>
```
- **Erreur possible :** `NoReverseMatch` si le nom d'URL dans `{% url '...' %}` n'existe pas dans `parking_app/urls.py`.

#### B.2 Supprimer un élément
- **Fichier :** `templates/parking_app/partials/_sidebar_nav.html` (lignes 41–44, exemple : lien `Django Admin`).
- **Procédure :** Supprimer le bloc `<a href="{% url 'admin:index' %}" ...>...</a>` (ou le commenter avec `{# ... #}` pour pouvoir le restaurer).

#### B.3 Ajouter une section
- **Fichier :** `templates/parking_app/dashboard.html` (après la ligne 253 dans la vue admin).
- **Code à ajouter :**
```html
<div class="card mb-4">
    <div class="card-header"><h6 class="mb-0 fw-bold text-navy">Informations Régie</h6></div>
    <div class="card-body">Service actif 24h/24 — Tarif infraction : 50 000 BIF.</div>
</div>
```

#### B.4 Modifier un titre
- **Fichier :** `templates/parking_app/dashboard.html` (ligne 15).
- **Code actuel :** `<span>{% trans "Supervision Consolidée des Parkings Publics" %}</span>`
- **Code à obtenir :** `<span>{% trans "Tableau de Supervision — Mairie de Bujumbura" %}</span>`

#### B.5 Ajouter un champ dans un formulaire (template + `forms.py`)
- **Fichiers :** `parking_app/forms.py` (`Meta.fields`) + template du formulaire (ex. `templates/parking_app/zones/zone_form.html`).
- **Exemple :** Si on ajoute `email` dans `ParkingZoneForm.Meta.fields`, on ajoute dans `zone_form.html` :
```html
<div class="col-md-6">
    <label for="{{ form.email.id_for_label }}" class="form-label small text-secondary">Email Responsable</label>
    {{ form.email }}
    {% if form.email.errors %}<div class="text-navy small fw-bold mt-1">{{ form.email.errors.0 }}</div>{% endif %}
</div>
```

#### B.6 Ajouter une colonne dans un tableau
- **Fichier :** `templates/parking_app/tickets/ticket_list.html` (lignes 75–160).
- **Procédure :** Ajouter `<th>Agent</th>` dans `<thead>` puis `<td data-label="Agent">{{ ticket.created_by.username|default:"-" }}</td>` dans `<tbody>`, et ajuster `colspan="11"` sur la ligne `{% empty %}`.

#### B.7 Modifier une barre de navigation
- **Fichier :** `templates/parking_app/partials/_sidebar_nav.html` (partagé entre bureau et mobile !) et `templates/base.html` (lignes 97–183 pour la topbar, lignes 223–243 pour la barre mobile basse).

#### B.8 Ajouter une icône
- **Fichier :** Tout template utilisant FontAwesome 6.5 (`<i class="fa-solid fa-car text-navy me-2" aria-hidden="true"></i>`).

---

### C. Modifications CSS (`static/css/custom.css`)

1. **Identifier classes et IDs :** Inspecteur du navigateur (`F12` -> Clic droit -> *Inspecter*), puis rechercher le nom de la classe dans `static/css/custom.css` (`grep -n ".stat-card" static/css/custom.css`).
2. **Modifier une classe existante :** Ex. `.plate-badge` (lignes 757–768) : changer `letter-spacing: 0.1em;` en `0.15em;`.
3. **Ajouter une nouvelle classe :** Ajouter à la fin de la section 8 de `static/css/custom.css` :
   ```css
   .bjm-highlight-box {
     border: 2px solid var(--bjm-navy);
     background-color: var(--bjm-navy-tint);
     padding: 1rem;
     border-radius: var(--bjm-radius-md);
   }
   ```
4. **Modifier un arrière-plan :** Changer `background-color` sur `.login-page` (ligne 89) ou `.card-header-navy` (ligne 564).
5. **Modifier les propriétés d'affichage (`display`) :** Ex. `.table-mobile-cards td` (ligne 691) utilise `display: flex;` ; `.table-mobile-cards thead` (ligne 671) utilise `display: none;`.
6. **Modifier Flexbox et Grid :** Dans `base.html`, `.app-wrapper` (ligne 157) est `display: flex;` et `.top-navbar` utilise les classes Bootstrap `d-flex align-items-center justify-content-between`. Les grilles utilisent `row` et `col-md-*`.
7. **Modifier états `:hover` et `:focus` :** Lignes 277–287 (`.sidebar-nav .nav-link:hover`), lignes 419–455 (`.btn-*:hover, :focus`), lignes 739–745 (`.form-control:focus`).

---

### D. Modifications Python et Django

#### D.1 Ajouter un champ à un modèle
1. **Fichier :** `parking_app/models.py` (ex. dans `ParkingZone`, après `description` ligne 78) :
   ```python
   address = models.CharField(max_length=200, blank=True, verbose_name="Adresse exacte")
   ```
2. **Autres fichiers :** `parking_app/forms.py` (`ParkingZoneForm.Meta.fields`), `templates/parking_app/zones/zone_form.html`.
3. **Commandes obligatoires :**
   ```bash
   .venv/bin/python manage.py makemigrations
   .venv/bin/python manage.py migrate
   ```
4. **Erreur fréquente :** `OperationalError: no such column` si vous oubliez `makemigrations` + `migrate`.

#### D.2 Modifier un modèle
- Ex. changer `INFRACTION_PENALTY_BIF = 50_000` (`parking_app/models.py`, ligne 259) ou `default=15` sur `Tariff.grace_period_minutes` (ligne 212). Toute modification de colonne/type de champ impose `makemigrations` + `migrate`.

#### D.3 Ajouter une fonction dans `views.py` + URL dans `urls.py`
1. **Dans `parking_app/views.py` :**
   ```python
   @login_required
   def active_vehicles_view(request):
       """Affiche uniquement les véhicules actuellement stationnés dans le périmètre de l'utilisateur."""
       tickets = get_scoped_tickets(request.user).filter(status='EN_COURS', is_active=True)
       return render(request, 'parking_app/tickets/ticket_list.html', {
           'page_obj': Paginator(tickets, 15).get_page(request.GET.get('page')),
           'form': TicketFilterForm(user=request.user),
           'total_count': tickets.count(),
           'is_agent': not request.user.is_admin_user(),
       })
   ```
2. **Dans `parking_app/urls.py` :**
   ```python
   path('tickets/active/', views.active_vehicles_view, name='ticket_active_list'),
   ```

#### D.4 Modifier une vue
- Ex. changer le nombre d'éléments par page dans `ticket_list` (`parking_app/views.py`, ligne 453) : `Paginator(tickets, 15)` -> `Paginator(tickets, 25)`.

#### D.5 Modifier une validation de formulaire
- **Fichier :** `parking_app/forms.py` — `TicketEntryForm.clean_plate_number` (lignes 210–213) :
  - Actuel : `if len(plate) < 3: raise ValidationError(...)`
  - Modifié : `if len(plate) < 4: raise ValidationError("La plaque doit contenir au moins 4 caractères.")`

#### D.6 Modifier une condition / Ajouter une vérification de permission
- **Fichier :** `parking_app/views.py` ou `parking_app/utils.py`.
- Pour restreindre une vue aux administrateurs : remplacer `@login_required` par `@admin_required` (`from .utils import admin_required`).
- Pour une vérification conditionnelle dans une vue : `if not request.user.is_admin_user(): ...`.

#### D.7 Modifier un message de succès ou d'erreur
- **Fichier :** `parking_app/views.py` — Ex. ligne 510 (`ticket_entry`) :
  `messages.success(request, f"Entrée enregistrée : {ticket.plate_number} (Ticket {ticket.ticket_number})")`

#### D.8 Ajouter une recherche / Modifier une requête ORM
- **Fichier :** `parking_app/views.py` — Dans `zone_list` (lignes 743–747) ou `ticket_list` (lignes 437–441) :
  Ajouter `| Q(created_by__username__icontains=q)` dans `tickets.filter(...)` pour chercher aussi par nom d'agent.

#### D.9 Ajouter une fonctionnalité simple (ex. export CSV des tickets)
- Créer une vue dans `views.py` utilisant `csv.writer(response)` avec `HttpResponse(content_type='text/csv')` et `ParkingTicket.objects.for_user(request.user)` puis déclarer sa route dans `parking_app/urls.py`.

---

### E. Modifications JavaScript (`static/js/agent-ux.js` et templates)

#### E.1 Modifier le comportement d'un bouton
- **Fichier :** `static/js/agent-ux.js` — `initPasswordToggles()` (lignes 155–175) ou `initFormSubmitLoading()` (lignes 180–196).
- Ex. changer le texte pendant le chargement (ligne 193) : `'Enregistrement...'`.

#### E.2 Ajouter une confirmation avant suppression
- **Fichier :** Template HTML contenant le bouton/formulaire de suppression ou désactivation (ex. `templates/parking_app/tickets/ticket_confirm_delete.html`, ligne 25).
- **Code à obtenir :**
  ```html
  <form method="post" onsubmit="return confirm('Confirmez-vous la suppression définitive de ce ticket ?');">
  ```

#### E.3 Modifier une interaction & affichage dynamique
- **Fichier :** `templates/parking_app/tickets/ticket_checkout.html` (lignes 165–220) : fonction `updateBillingState()` qui affiche/masque `#infractionFieldsCollapse` et `#displayedFineTag` via `classList.toggle('d-none', !isInfraction)`.

#### E.4 Ajouter une validation côté client
- **Fichier :** `static/js/agent-ux.js` — `initPlateInputs()` (lignes 47–68) : ajouter un contrôle regex (ex. `/^[A-Z0-9\s-]+$/`) avant de marquer `is-valid`.
- **Précaution :** Toujours doubler la validation côté serveur dans `forms.py` !

---

## Chapitre 5 : Les modifications fréquentes et leurs emplacements

| Modification demandée | Fichier | Section ou sélecteur exact | Autres fichiers concernés |
| :--- | :--- | :--- | :--- |
| Changer le background général | `static/css/custom.css` | `:root { --bjm-bg }` (ligne 18) et `.login-page` (ligne 89) | `templates/base.html`, `login.html` |
| Changer la couleur du menu latéral | `static/css/custom.css` | `.sidebar` (ligne 171) et `.mobile-offcanvas-sidebar` (ligne 193) | `templates/base.html` |
| Changer la couleur des boutons | `static/css/custom.css` | `.btn-primary` (ligne 411) et `.btn-outline-primary` (ligne 428) | Tous les templates HTML |
| Changer les couleurs des tableaux | `static/css/custom.css` | `.table th` (ligne 648) et `.table-hover tbody tr:hover td` (ligne 665) | Templates contenant `<table>` |
| Modifier le menu de navigation | `templates/parking_app/partials/_sidebar_nav.html` | Balises `<a class="nav-link">` | `templates/base.html` (barre mobile lignes 223–243) |
| Ajouter un champ utilisateur/zone/ticket | `parking_app/models.py` | Classe modèle concernée (`CustomUser`, `ParkingZone`, `ParkingTicket`) | `forms.py`, template `*_form.html`, `migrations/` |
| Modifier une vue / requête ORM | `parking_app/views.py` | Fonction cible (ex. `dashboard`, `ticket_list`, `ticket_checkout`) | Template associé |
| Modifier une route / URL | `parking_app/urls.py` | Liste `urlpatterns` (lignes 4–54) | `bujumbura_parking_project/urls.py`, `{% url %}` |
| Modifier une validation de formulaire | `parking_app/forms.py` | Méthode `clean_<champ>()` ou `clean()` | Vue et template du formulaire |
| Modifier les graphiques Dashboard | `templates/parking_app/dashboard.html` | `{% block extra_js %}` (`revenueFlowChart`, `zoneOccupancyChart`) | `parking_app/views.py` (`dashboard`) |
| Modifier l'amende d'infraction | `parking_app/models.py` | `ParkingTicket.INFRACTION_PENALTY_BIF = 50_000` (ligne 259) | `ticket_checkout.html`, `utils.py` (PDF) |
| Modifier les textes PDF officiels | `parking_app/utils.py` | `generate_ticket_pdf` (ligne 96) / `generate_financial_report_pdf` (ligne 223) | `views.py` (`ticket_pdf`, `report_financial`) |
| Modifier les validations JS client | `static/js/agent-ux.js` | `initPlateInputs`, `initChangeCalculator`, `initPasswordToggles` | `ticket_entry.html`, `ticket_checkout.html`, `login.html` |

---

## Chapitre 6 : Exercices pratiques de modification (20 exercices)

> **Conseil de travail :** Faites chaque modification seul dans un premier temps à l'aide des chapitres précédents, vérifiez le résultat dans le navigateur ou via `.venv/bin/python manage.py test`, puis comparez avec la section **Solutions détaillées** à la fin du chapitre.

### Énoncés des 20 exercices

1. **Exercice 1 (CSS) :** « Remplacez la couleur de fond générale blanche-grise par un gris plus contrasté (`#E2E8F0`). » *(Fichiers : `static/css/custom.css`)*
2. **Exercice 2 (CSS) :** « Changez la couleur des boutons principaux en bleu marine plus clair (`#1E40AF`) et la couleur de survol en `#1E3A8A`. » *(Fichiers : `static/css/custom.css`)*
3. **Exercice 3 (CSS) :** « Augmentez la largeur du menu latéral gauche à `290px`. » *(Fichiers : `static/css/custom.css`)*
4. **Exercice 4 (HTML) :** « Renommez le titre principal du tableau de bord administrateur en *"Console Centrale — Régie des Parkings de Bujumbura"*. » *(Fichiers : `templates/parking_app/dashboard.html`)*
5. **Exercice 5 (HTML) :** « Ajoutez un lien direct vers le *Rapport Financier* dans le menu latéral sous la rubrique *Rapports*. » *(Fichiers : `templates/parking_app/partials/_sidebar_nav.html`)*
6. **Exercice 6 (HTML) :** « Ajoutez une colonne *"Agent Entrée"* dans le tableau des tickets pour afficher le nom d'utilisateur qui a enregistré l'entrée. » *(Fichiers : `templates/parking_app/tickets/ticket_list.html`)*
7. **Exercice 7 (HTML/CSS) :** « Ajoutez un badge affichant le matricule (`badge_id`) dans l'encadré profil du menu latéral gauche. » *(Fichiers : `templates/base.html`)*
8. **Exercice 8 (Modèle + Formulaire + Template) :** « Ajoutez un champ optionnel `emergency_contact` (téléphone d'urgence) sur `CustomUser`, rendez-le éditable à la création/modification d'utilisateur et affichez-le sur la page Profil. » *(Fichiers : `models.py`, `forms.py`, `user_form.html`, `profile.html`)*
9. **Exercice 9 (Validation Formulaire) :** « Exigez que la plaque d'immatriculation contienne au moins `5` caractères lors de l'enregistrement d'une entrée. » *(Fichiers : `parking_app/forms.py`)*
10. **Exercice 10 (Validation Formulaire) :** « Empêchez la création d'une zone avec une capacité inférieure à `5` places. » *(Fichiers : `parking_app/forms.py`)*
11. **Exercice 11 (Vue + Message) :** « Modifiez le message de confirmation après clôture d'un ticket pour y inclure le mode de paiement utilisé. » *(Fichiers : `parking_app/views.py`)*
12. **Exercice 12 (Permission) :** « Restreignez la consultation du rapport financier (`/reports/financial/`) aux seuls administrateurs. » *(Fichiers : `parking_app/views.py`)*
13. **Exercice 13 (Recherche ORM) :** « Permettez de rechercher un ticket dans `/tickets/` également par le nom d'utilisateur de l'agent qui l'a créé. » *(Fichiers : `parking_app/views.py`, `parking_app/forms.py`)*
14. **Exercice 14 (Pagination) :** « Passez le nombre de tickets affichés par page de `15` à `20` et le nombre de logs d'audit de `25` à `50`. » *(Fichiers : `parking_app/views.py`)*
15. **Exercice 15 (Vue + URL + Template) :** « Créez une nouvelle route `/tickets/cancelled/` qui n'affiche que les tickets annulés (`status='ANNULE'`) dans le périmètre de l'utilisateur. » *(Fichiers : `views.py`, `urls.py`)*
16. **Exercice 16 (Règle métier) :** « Changez la période de grâce par défaut dans `calculate_bill()` de `15` à `20` minutes lorsque aucun tarif spécifique n'existe. » *(Fichiers : `parking_app/models.py`)*
17. **Exercice 17 (JavaScript) :** « Ajoutez une boîte de confirmation JavaScript avant de soumettre le formulaire de désactivation d'un ticket. » *(Fichiers : `templates/parking_app/tickets/ticket_deactivate.html`)*
18. **Exercice 18 (JavaScript) :** « Modifiez la validation live des plaques dans `agent-ux.js` pour correspondre au seuil de `5` caractères minimum. » *(Fichiers : `static/js/agent-ux.js`)*
19. **Exercice 19 (Rapports / Seuil) :** « Ajoutez une option `"Plus de 2 heures"` dans le filtre des véhicules en dépassement et passez le seuil par défaut à `6` heures. » *(Fichiers : `parking_app/views.py`, `templates/parking_app/reports/report_violations.html`)*
20. **Exercice 20 (PDF / Impression) :** « Ajoutez la mention *"Document officiel — Mairie de Bujumbura"* dans le pied de page du reçu web imprimable. » *(Fichiers : `templates/parking_app/tickets/ticket_print.html`)*

---

### Solutions détaillées des 20 exercices

1. **Sol. 1 :** Dans `static/css/custom.css` lignes 18 et 41, remplacer `#F8FAFC` par `#E2E8F0`.
2. **Sol. 2 :** Dans `static/css/custom.css` lignes 411–426, remplacer `var(--bjm-navy)` par `#1E40AF` sur `.btn-primary` et `var(--bjm-navy-hover)` par `#1E3A8A` sur `.btn-primary:hover`.
3. **Sol. 3 :** Dans `static/css/custom.css` ligne 28, modifier `--bjm-sidebar-width: 290px;`.
4. **Sol. 4 :** Dans `templates/parking_app/dashboard.html` ligne 15, remplacer `Supervision Consolidée des Parkings Publics` par `Console Centrale — Régie des Parkings de Bujumbura`.
5. **Sol. 5 :** Dans `templates/parking_app/partials/_sidebar_nav.html` après la ligne 31, ajouter :
   ```html
   <a href="{% url 'report_financial' %}" class="nav-link {% if request.resolver_match.url_name == 'report_financial' %}active{% endif %}">
       <i class="fa-solid fa-file-invoice-dollar" aria-hidden="true"></i>
       <span>{% trans "Rapport Financier" %}</span>
   </a>
   ```
6. **Sol. 6 :** Dans `templates/parking_app/tickets/ticket_list.html`, ajouter `<th>{% trans "Agent Entrée" %}</th>` dans `<thead>`, `<td data-label="Agent">{{ ticket.created_by.username|default:"-" }}</td>` dans `<tbody>`, et changer `colspan="10"` en `colspan="11"`.
7. **Sol. 7 :** Dans `templates/base.html` ligne 44, ajouter `{% if request.user.badge_id %} &bull; {{ request.user.badge_id }}{% endif %}`.
8. **Sol. 8 :**
   - `parking_app/models.py` dans `CustomUser` : `emergency_contact = models.CharField(max_length=25, blank=True, verbose_name="Contact d'urgence")`.
   - Exécuter `.venv/bin/python manage.py makemigrations` puis `.venv/bin/python manage.py migrate`.
   - Ajouter `'emergency_contact'` dans `CustomUserCreationForm.Meta.fields` et `CustomUserUpdateForm.Meta.fields` (`parking_app/forms.py`).
   - Afficher `{{ form.emergency_contact }}` dans `user_form.html` et `{{ request.user.emergency_contact|default:"Non renseigné" }}` dans `profile.html`.
9. **Sol. 9 :** Dans `parking_app/forms.py` ligne 212 (`TicketEntryForm.clean_plate_number`), remplacer `if len(plate) < 3:` par `if len(plate) < 5:`.
10. **Sol. 10 :** Dans `parking_app/forms.py` (`ParkingZoneForm`), ajouter :
    ```python
    def clean_total_spots(self):
        spots = self.cleaned_data.get('total_spots') or 0
        if spots < 5:
            raise ValidationError("Une zone doit contenir au minimum 5 places.")
        return spots
    ```
11. **Sol. 11 :** Dans `parking_app/views.py` lignes 603–606 (`ticket_checkout`), remplacer le message par :
    `f"Sortie validée pour {ticket.plate_number} ! {ticket.amount_paid:,.0f} BIF encaissés ({ticket.get_payment_method_display()})."`
12. **Sol. 12 :** Dans `parking_app/views.py` ligne 1280 (`report_financial`), remplacer `@login_required` par `@admin_required`.
13. **Sol. 13 :** Dans `parking_app/views.py` lignes 438–441 (`ticket_list`), modifier le filtre :
    `tickets = tickets.filter(Q(plate_number__icontains=q) | Q(ticket_number__icontains=q) | Q(created_by__username__icontains=q))`
14. **Sol. 14 :** Dans `parking_app/views.py`, changer `Paginator(tickets, 15)` (ligne 453) en `20`, et `Paginator(logs, 25)` (ligne 1159) en `50`.
15. **Sol. 15 :** Ajouter dans `views.py` :
    ```python
    @login_required
    def ticket_cancelled_list(request):
        tickets = get_scoped_tickets(request.user).filter(status='ANNULE')
        page_obj = Paginator(tickets, 15).get_page(request.GET.get('page'))
        return render(request, 'parking_app/tickets/ticket_list.html', {
            'page_obj': page_obj,
            'form': TicketFilterForm(user=request.user),
            'total_count': tickets.count(),
            'is_agent': not request.user.is_admin_user(),
        })
    ```
    Puis dans `urls.py` : `path('tickets/cancelled/', views.ticket_cancelled_list, name='ticket_cancelled_list'),`.
16. **Sol. 16 :** Dans `parking_app/models.py` ligne 462, remplacer `grace_period = tariff.grace_period_minutes if tariff else 15` par `... else 20`.
17. **Sol. 17 :** Dans `templates/parking_app/tickets/ticket_deactivate.html` ligne 25, modifier `<form method="post">` en `<form method="post" onsubmit="return confirm('Confirmer l\'annulation de ce ticket ?');">`.
18. **Sol. 18 :** Dans `static/js/agent-ux.js` ligne 52, remplacer `if (val.length < 3)` par `if (val.length < 5)` et adapter le texte ligne 56.
19. **Sol. 19 :** Dans `views.py` (`report_violations`), remplacer `request.GET.get('hours', 8)` par `request.GET.get('hours', 6)` et le `except` par `threshold_hours = 6` ; dans `report_violations.html`, ajouter `<option value="2" {% if threshold_hours == 2 %}selected{% endif %}>Plus de 2 heures</option>`.
20. **Sol. 20 :** Dans `templates/parking_app/tickets/ticket_print.html` dans `.receipt-footer`, ajouter `<div class="fw-bold mt-1">Document officiel — Mairie de Bujumbura</div>`.

---

## Chapitre 7 : Commandes indispensables (système Linux + `.venv`)

```bash
# 1. Se placer dans le projet et activer l'environnement virtuel
cd /home/akilimali/projects/gestion-parking
source .venv/bin/activate

# 2. Installer / vérifier les dépendances
pip install -r requirements.txt

# 3. Vérifier l'état du projet (zéro erreur)
python manage.py check

# 4. Créer et appliquer les migrations après modification de models.py
python manage.py makemigrations
python manage.py migrate

# 5. Créer un superutilisateur (administrateur)
python manage.py createsuperuser

# 6. Réinitialiser le mot de passe d'un utilisateur
python manage.py changepassword <username>

# 7. Lancer le serveur de développement local
python manage.py runserver

# 8. Exécuter la suite complète des 21 tests automatisés
python manage.py test

# 9. Collecter les fichiers statiques (si déploiement production)
python manage.py collectstatic --noinput

# 10. Sauvegarder et restaurer la base SQLite avant une manipulation risquée
cp db.sqlite3 db.sqlite3.backup_$(date +%Y%m%d_%H%M%S)
# Restauration :
# cp db.sqlite3.backup_YYYYMMDD_HHMMSS db.sqlite3
```

---

## Chapitre 8 : Diagnostic et résolution des erreurs

### Comment lire un traceback Django
Un traceback Django (page jaune en `DEBUG=True` ou terminal) se lit **de bas en haut** :
1. **Dernière ligne :** Le type exact d'erreur et le message (ex. `NoReverseMatch: Reverse for 'xxx' not found`).
2. **Avant-derniers blocs :** Le chemin du fichier, le numéro de ligne (`line 42`) et le nom de la fonction de votre projet (`parking_app/views.py`, `templates/...`) — ce sont vos lignes à corriger en priorité avant les fichiers internes de `.venv/.../django/`.

### Tableau des 11 erreurs fréquentes

| Erreur | Cause probable dans ce projet | Solution rapide |
| :--- | :--- | :--- |
| `TemplateDoesNotExist` | Chemin mal orthographié dans `render(request, 'parking_app/...')` | Vérifier l'arborescence exacte sous `templates/parking_app/`. |
| `NoReverseMatch` | Nom d'URL inexistant dans `{% url 'nom' %}` ou `redirect('nom')`, ou argument `<int:pk>` manquant | Comparer avec `name='...'` dans `parking_app/urls.py`. |
| `FieldError` | Champ inexistant utilisé dans `.filter()`, `.order_by()` ou `Meta.fields` | Vérifier les noms exacts des attributs dans `parking_app/models.py`. |
| `OperationalError` | Base SQLite non migrée après ajout d'un champ (`no such column`) ou BDD verrouillée | Exécuter `python manage.py makemigrations` puis `python manage.py migrate`. |
| `IntegrityError` | Doublon sur champ `unique=True` (`username`, `badge_id`, `code`, `ticket_number`) ou `NOT NULL` manquant | Vérifier l'unicité, ou passer `None` au lieu de `""` pour `badge_id`. |
| Erreurs de migrations | Conflit entre `models.py` et `parking_app/migrations/` | Exécuter `python manage.py showmigrations` et `makemigrations --check --dry-run`. |
| `ImportError` / `ModuleNotFoundError` | Environnement `.venv` non activé ou import circulaire entre fichiers | Activer `source .venv/bin/activate` et vérifier les imports relatifs (`from .models import ...`). |
| Erreurs CSS (changement invisible) | Cache navigateur ou sélecteur écrasé par Bootstrap | Vider le cache (`Ctrl + Shift + R`), inspecter avec `F12`, vérifier l'ordre/spécificité CSS. |
| Erreurs JavaScript | Apostrophe non échappée dans `{% trans %}` ou ID DOM inexistant (`null`) | Ouvrir la console (`F12` -> Console), utiliser `|escapejs` dans les templates. |
| Erreurs de permissions (`302`/`403`/`404`) | Agent connecté accédant à une vue `@admin_required` ou un ticket d'une autre zone (`for_user()`) | Se connecter avec un compte `ADMIN` ou vérifier `assigned_zone` de l'agent. |
| Erreurs de connexion à la BDD | Fichier `db.sqlite3` absent, déplacé ou sans droits d'écriture | Vérifier `ls -la db.sqlite3` et `DATABASES` dans `settings.py`. |
