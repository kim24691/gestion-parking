# Sécurité Applicative — Régie des Parkings de Bujumbura

## 1. Mesures de sécurité implémentées

1. **Authentification et protection contre l'énumération :**
   - Mots de passe hachés via `PBKDF2-SHA256` (validateur `MinimumLengthValidator(min_length=8)`, `UserAttributeSimilarityValidator`, `NumericPasswordValidator`).
   - Backend `MatriculeOrUsernameBackend` effectuant un hachage factice sur utilisateur inexistant afin de limiter les attaques temporelles.
   - Message d'erreur générique unique sur `/login/` (aucune fuite sur l'existence ou l'état d'activation du compte).
   - Suppression totale des identifiants et mots de passe de démonstration de la page de connexion et de la documentation publique.

2. **Contrôle d'accès basé sur les rôles (RBAC) et isolation par zone :**
   - Vérification stricte côté serveur via `@login_required` et `@admin_required`.
   - Filtrage systématique des tickets par `ParkingTicket.objects.for_user(request.user)` empêchant un agent de consulter ou modifier les tickets d'une autre zone (réponse `404`).
   - Accès au journal d'audit (`/audit/`) et à l'API statistique (`/api/dashboard-chart-data/`) réservé à l'administrateur.

3. **Protection contre les requêtes falsifiées (CSRF) et mutations d'état :**
   - Protection CSRF active sur tous les formulaires.
   - Déconnexion (`/logout/`), bascule de statut zone (`/zones/<pk>/toggle/`) et bascule de statut utilisateur (`/users/<pk>/toggle/`) restreints à `POST` (`@require_POST`).

4. **Validation métier côté serveur :**
   - Vérification de disponibilité des places et d'absence de doublon de plaque en cours à l'entrée.
   - Validation que le montant encaissé (`amount_paid`) est positif et au moins égal au montant dû calculé côté serveur (`expected_due`).
   - Validation sûre des paramètres de requête sur les rapports (aucune erreur 500 sur dates ou seuils malformés).

5. **Durcissement des sessions et en-têtes :**
   - `SESSION_COOKIE_HTTPONLY = True`, `CSRF_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = 'Lax'`, `X_FRAME_OPTIONS = 'DENY'`, expiration de session à 8 heures (`SESSION_COOKIE_AGE = 28800`).
   - Traçabilité complète des connexions, déconnexions et opérations critiques dans `ActivityLog` avec adresse IP.
