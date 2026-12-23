# Guide d'Administration

## 1. Espace Administrateur Municipal

L'administrateur dispose d'une vue consolidée sur l'ensemble des zones de la Mairie de Bujumbura :
- Tableau de bord global : places libres totales, occupation globale, recettes du jour et du mois en BIF, graphiques d'évolution (7 jours) et d'occupation par zone, tableau financier par zone.
- Accès complet aux modules de configuration : Utilisateurs, Zones, Grille Tarifaire, Audit Trail et Django Admin.

## 2. Gestion des zones de parking (`/zones/`)

- **Créer une zone** : Cliquer sur *Ajouter une Nouvelle Zone*, renseigner le nom, le code unique (ex. `CV`, `ROH`), la description, la capacité totale et le tarif horaire par défaut.
- **Modifier une zone** : Ajuster la capacité ou le tarif par défaut depuis la carte de la zone.
- **Activer / Désactiver une zone** : Utiliser le bouton *Désactiver* / *Activer* (soumis en `POST` avec confirmation). Une zone inactive n'accepte plus de nouvelles entrées.

## 3. Gestion des véhicules et de la tarification (`/tariffs/`)

- **Types de véhicules** : Ajouter ou modifier les catégories (`VOITURE`, `MOTO`, `BUS`, `CAMION`) avec tarif horaire et tarif journalier standards.
- **Règles tarifaires** : Définir des tarifs `HOURLY`, `DAILY` ou `FIXED` généraux (toutes zones) ou spécifiques à une zone, avec période de grâce en minutes et plafond journalier.
- **Priorité de calcul** : Le système applique d'abord un tarif actif spécifique à la zone et au type de véhicule, sinon le tarif général, sinon le tarif par défaut du type de véhicule.

## 4. Gestion des tickets et suppressions

- L'administrateur peut enregistrer et clôturer des tickets dans toutes les zones.
- La **suppression physique définitive** d'un ticket (`/tickets/<pk>/delete/`) est strictement réservée à l'administrateur, précédée d'une page de confirmation et journalisée dans `ActivityLog`.

## 5. Traçabilité et Audit Trail (`/audit/`)

- Accessible uniquement aux administrateurs (`@admin_required`).
- Permet de filtrer par texte libre (plaque, détail, IP), type d'action, utilisateur et date.
- Les journaux `ActivityLog` sont en lecture seule dans Django Admin (`has_add_permission = False`, `has_change_permission = False`).

## 6. Rapports officiels et export PDF

- **Rapport financier (`/reports/financial/`)** : Filtrage par période, ventilation par zone, catégorie de véhicule et mode de paiement, et export PDF A4 officiel prêt pour signature (`?export=pdf`).
- **Bilan de trafic (`/reports/traffic/`)** : Entrées, sorties et recettes quotidiennes sur une plage de dates.
- **Infractions & dépassements (`/reports/violations/`)** : Filtrage par seuil horaire (4h à 24h) et régularisation directe.
