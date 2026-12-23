# Présentation du Projet — Régie des Parkings de Bujumbura

## 1. Contexte institutionnel

La **Mairie de Bujumbura** supervise le stationnement public sur plusieurs artères et pôles commerciaux stratégiques de la ville (Centre-Ville, Rohero, Place de l'Indépendance, Marché Central, Quartier Asiatique). L'application **Régie des Parkings** fournit aux services municipaux et aux agents de terrain un outil unifié d'enregistrement des véhicules, de facturation en **Francs Burundi (BIF)** et de suivi financier.

## 2. Périmètre fonctionnel implémenté

1. **Authentification et contrôle d'accès (RBAC)**
   - Connexion sécurisée par nom d'utilisateur ou matricule (`badge_id`).
   - Distinction nette entre **Administrateur Municipal** (`ADMIN`) et **Agent de Parking / Contrôleur** (`AGENT`).
   - Cloisonnement strict des données par zone d'affectation pour les agents.

2. **Gestion opérationnelle des tickets**
   - Enregistrement d'entrée avec contrôle de plaque active et capacité de la zone.
   - Numérotation unique automatique (`BJM-YYYYMMDD-XXXXXX`).
   - Calcul automatique du montant selon la durée, la période de grâce et la grille tarifaire.
   - Constat d'infraction avec application automatique de l'amende forfaitaire (`50 000 BIF`).
   - Impression thermique web et génération de ticket PDF via ReportLab.
   - Désactivation logique motivée et suppression physique réservée à l'administrateur.

3. **Supervision, tarification et rapports**
   - Tableaux de bord dédiés (vue consolidée avec graphiques pour l'administrateur ; vue opérationnelle de zone pour l'agent).
   - Configuration des zones, catégories de véhicules et tarifs (horaire, journalier, fixe).
   - Rapports de trafic journalier, rapports financiers (web + PDF A4 officiel) et détection des dépassements (> 8 heures).
   - Journal d'audit (`ActivityLog`) horodaté avec adresse IP.

4. **Identité visuelle et ergonomie**
   - Design institutionnel sobre à deux couleurs principales : **Bleu foncé** (`#0F294A`) et **Blanc** (`#FFFFFF`), complété par des gris neutres pour la lisibilité.
   - Interface responsive adaptée aux ordinateurs de bureau, tablettes et smartphones.
   - Multilinguisme natif : Français (`fr`), Kirundi (`rn`), Anglais (`en`).
