# GUIDE D'ADMINISTRATION ET DE GESTION DES ACCÈS

> **Document à usage interne réservé aux administrateurs municipaux de la Régie des Parkings de Bujumbura.**  
> Aucun mot de passe réel ne doit être publié dans ce document, dans le code source, ni dans le dépôt Git.

---

## 1. Types de comptes

Le modèle `CustomUser` (`parking_app/models.py`) gère deux profils distincts :

1. **Administrateur Municipal (`role = 'ADMIN'`)** :
   - Accès complet aux tableaux de bord consolidés, aux zones, à la tarification, aux utilisateurs, aux suppressions définitives et au journal d'audit (`ActivityLog`).
   - Peut opérer sur l'ensemble des zones (`assigned_zone` optionnel).
2. **Agent de Parking / Contrôleur (`role = 'AGENT'`)** :
   - Accès strictement limité à sa zone d'affectation (`assigned_zone`).
   - Opérations autorisées : enregistrement d'entrées, consultation/clôture des tickets de sa zone, encaissement en BIF, constat d'infraction, désactivation logique motivée, impression/PDF et consultation des rapports de sa zone.
   - Sans zone assignée (`assigned_zone = None`), l'agent ne visualise aucun ticket et reçoit un message l'invitant à contacter l'administrateur.

## 2. Procédure de création d'un administrateur

### Via l'interface web (recommandé)
1. Connectez-vous avec un compte `ADMIN`.
2. Ouvrez **Administration → Gestion Utilisateurs** (`/users/`) puis cliquez sur **Créer un Utilisateur**.
3. Renseignez :
   - `Nom d'utilisateur` unique (ex. `admin_prenom`)
   - `Rôle dans le système` : **Administrateur (`ADMIN`)**
   - `Prénom`, `Nom de famille`, `Email`, `Téléphone (+257)`
   - `Matricule / Badge` (ex. `ADM-BJM-XXX`)
   - `Mot de passe initial` conforme aux validateurs Django (minimum 8 caractères, non entièrement numérique, non similaire à l'identifiant).
4. Activez `Compte Actif` et enregistrez.

### Via la ligne de commande (superutilisateur initial)
```bash
python manage.py createsuperuser
```
Complétez ensuite les champs `role = 'ADMIN'` et `badge_id` dans `/users/` ou `/admin/`.

## 3. Procédure de création d'un agent

1. Connectez-vous en tant qu'administrateur et allez sur `/users/create/`.
2. Sélectionnez le rôle **Agent de Parking / Contrôleur (`AGENT`)**.
3. Attribuez obligatoirement une **Zone d'Affectation Principale** (`Rohero`, `Centre-Ville`, `Place de l'Indépendance`, `Marché Central`, `Asian`, etc.).
4. Attribuez un **Matricule / Badge unique** (normalisé automatiquement en majuscules, ex. `AGT-ROH-02`).
5. Définissez un mot de passe temporaire fort à communiquer par canal sécurisé à l'agent, puis demandez à l'agent de le modifier dès sa première connexion via **Mon Profil**.

## 4. Procédure de réinitialisation d'un mot de passe

### Par l'utilisateur lui-même
1. Accéder à **Mon Profil** (`/profile/`).
2. Saisir l'ancien mot de passe puis le nouveau mot de passe deux fois.
3. Cliquer sur **Mettre à jour le mot de passe** (la session reste active via `update_session_auth_hash`).

### Par un administrateur
1. Aller dans **Gestion Utilisateurs** (`/users/`) et cliquer sur **Modifier** pour le compte ciblé (`/users/<id>/edit/`).
2. Saisir un nouveau mot de passe robuste dans le champ **Nouveau mot de passe (Optionnel)** (validé par `validate_password`).
3. Enregistrer et transmettre le mot de passe temporaire par un canal privé.

### En ligne de commande (administrateur système)
```bash
python manage.py changepassword <identifiant>
```

## 5. Gestion des rôles et permissions

- Le contrôle d'accès repose côté serveur sur :
  - `@login_required` pour toutes les vues métier.
  - `@admin_required` (`parking_app/utils.py`) pour la gestion des utilisateurs, le CRUD des zones/tarifs, la suppression physique des tickets, le journal d'audit (`/audit/`) et l'API graphique (`/api/dashboard-chart-data/`).
  - `ParkingTicket.objects.for_user(user)` (`parking_app/models.py`) pour filtrer automatiquement les tickets par `assigned_zone` pour les agents.
- Ne jamais attribuer `is_superuser=True` ou `role='ADMIN'` à un agent de terrain.

## 6. Gestion des matricules

- Le champ `badge_id` (`CustomUser.badge_id`) est unique dans la base de données.
- Lors de la saisie dans le formulaire utilisateur, le matricule est nettoyé (`.strip().upper()`) et converti en `None` s'il est vide afin de préserver la contrainte d'unicité.
- Convention recommandée :
  - Administrateurs : `ADM-BJM-XXX`
  - Agents par zone : `AGT-<CODE_ZONE>-XX` (ex. `AGT-ROH-01`, `AGT-CV-02`)
  - Contrôleurs : `CTRL-BJM-XX`

## 7. Procédure de connexion

- L'authentification accepte soit le **nom d'utilisateur (`username`)**, soit le **matricule (`badge_id`)**, de manière insensible à la casse (`MatriculeOrUsernameBackend`).
- La page `/login/` ne divulgue aucune information sur les comptes existants et retourne un message d'erreur générique en cas d'échec (identifiant inconnu, mot de passe erroné ou compte désactivé).
- Chaque connexion réussie est enregistrée dans `ActivityLog` (`action='CONNEXION'`) avec l'adresse IP du client.

## 8. Procédure de désactivation d'un compte

1. Ouvrir **Gestion Utilisateurs** (`/users/`).
2. Cliquer sur l'icône de désactivation de l'utilisateur concerné et confirmer la boîte de dialogue (requête `POST` protégée par CSRF).
3. Le champ `is_active` passe à `False`, bloquant immédiatement toute nouvelle authentification.
4. L'action est tracée dans `ActivityLog` (`DESACTIVATION`). Un administrateur ne peut pas désactiver son propre compte depuis cette vue.
5. **Principe d'audit :** Ne jamais supprimer physiquement un compte ayant déjà émis ou encaissé des tickets afin de préserver l'intégrité historique.

## 9. Procédure de récupération d'un accès

- **Agent bloqué / mot de passe oublié :** L'agent contacte l'administrateur municipal qui vérifie son identité, vérifie l'état `is_active` du compte, réinitialise le mot de passe dans `/users/<id>/edit/` et journalise l'opération.
- **Perte totale d'accès administrateur :** Un administrateur système disposant d'un accès serveur exécute :
  ```bash
  python manage.py changepassword admin
  ```
  ou crée un administrateur de secours via `python manage.py createsuperuser`.

## 10. Comptes existants identifiés dans la base de données

L'audit de la base de données existante (`db.sqlite3`) a permis d'identifier les quatre comptes opérationnels suivants (créés lors de l'initialisation historique du projet) :

| Identifiant | Matricule | Rôle | Zone assignée | État après audit |
| :--- | :--- | :--- | :--- | :--- |
| `admin` | `ADM-BJM-001` | Administrateur (`ADMIN`, `is_superuser=True`) | Toutes les zones | Actif |
| `agent_rohero` | `AGT-ROH-01` | Agent de Parking (`AGENT`) | Rohero (`ROH`) | Actif (réactivé après désactivation de test du 16/10/2026) |
| `agent_centre` | `AGT-CV-02` | Agent de Parking (`AGENT`) | Centre-Ville (`CV`) | Actif |
| `controleur` | `CTRL-BJM-03` | Agent de Parking (`AGENT`) | Place de l'Indépendance (`PLI`) | Actif |

> **Action obligatoire avant mise en production :** Tous les mots de passe hérités de la phase de développement doivent être remplacés par des mots de passe uniques et robustes via `/users/` ou `python manage.py changepassword`. La référence opérationnelle locale hors dépôt est stockée dans le fichier non versionné `docs/.acces_prive.local.md`.
