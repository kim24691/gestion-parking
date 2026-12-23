# Documentation de la Base de Données

## 1. Moteur et configuration

- **SGBD par défaut :** SQLite (`db.sqlite3`) via `django.db.backends.sqlite3`.
- **Fuseau horaire :** `Africa/Bujumbura` (`USE_TZ = True`).
- **Clé primaire par défaut :** `BigAutoField`.

## 2. Schéma des tables (`parking_app`)

### `parking_app_customuser` (`CustomUser`)
Hérite d'`AbstractUser` avec ajout des champs :
- `role` (`VARCHAR(10)`, `ADMIN` | `AGENT`, défaut `AGENT`)
- `phone` (`VARCHAR(25)`, optionnel)
- `badge_id` (`VARCHAR(30)`, unique, nullable, matricule professionnel)
- `assigned_zone_id` (FK vers `ParkingZone`, `ON DELETE SET NULL`, nullable)

### `parking_app_parkingzone` (`ParkingZone`)
- `name` (`VARCHAR(100)`, unique)
- `code` (`VARCHAR(20)`, unique, ex: `CV`, `ROH`, `PLI`, `MC`, `ASI`)
- `description` (`TEXT`)
- `total_spots` (`INTEGER UNSIGNED`, `>= 1`)
- `hourly_rate_default` (`DECIMAL(10,0)`, défaut `1000` BIF)
- `is_active` (`BOOLEAN`, défaut `True`)
- `created_at` (`DATETIME`)

### `parking_app_vehicletype` (`VehicleType`)
- `code` (`VARCHAR(30)`, unique, ex: `VOITURE`, `MOTO`, `BUS`, `CAMION`)
- `name` (`VARCHAR(60)`)
- `icon_class` (`VARCHAR(50)`)
- `default_hourly_rate` (`DECIMAL(10,0)`)
- `default_daily_rate` (`DECIMAL(10,0)`)
- `description` (`VARCHAR(200)`)
- `is_active` (`BOOLEAN`)

### `parking_app_tariff` (`Tariff`)
- `vehicle_type_id` (FK `VehicleType`, `CASCADE`)
- `zone_id` (FK `ParkingZone`, `CASCADE`, nullable = tarif général)
- `tariff_type` (`HOURLY` | `DAILY` | `FIXED`)
- `amount_bif` (`DECIMAL(10,0)`)
- `grace_period_minutes` (`INTEGER UNSIGNED`, défaut `15`)
- `max_daily_cap_bif` (`DECIMAL(10,0)`, nullable)
- `is_active` (`BOOLEAN`)
- `created_at`, `updated_at` (`DATETIME`)

### `parking_app_parkingticket` (`ParkingTicket`)
- `ticket_number` (`VARCHAR(35)`, unique, indexé)
- `plate_number` (`VARCHAR(25)`, indexé, normalisé en majuscules)
- `vehicle_type_id` (FK `VehicleType`, `PROTECT`)
- `zone_id` (FK `ParkingZone`, `PROTECT`)
- `entry_time` (`DATETIME`, indexé)
- `exit_time` (`DATETIME`, nullable, indexé)
- `created_by_id`, `closed_by_id`, `deactivated_by_id` (FK `CustomUser`, `SET NULL`)
- `status` (`EN_COURS` | `PAYE` | `ANNULE` | `EN_INFRACTION`, indexé)
- `duration_minutes` (`INTEGER UNSIGNED`)
- `parking_fee`, `infraction_fine`, `amount_due`, `amount_paid` (`DECIMAL`)
- `has_infraction` (`BOOLEAN`, indexé), `infraction_type`, `infraction_reason`
- `payment_method` (`ESPECES` | `LUMICASH` | `ECOCASH` | `BANQUE`), `payment_reference`
- `is_active` (`BOOLEAN`, indexé), `cancellation_reason`, `deactivated_at`

### `parking_app_activitylog` (`ActivityLog`)
- `user_id` (FK `CustomUser`, `SET NULL`, nullable)
- `action` (`VARCHAR(30)`, indexé)
- `target_model` (`VARCHAR(60)`, indexé)
- `target_id` (`VARCHAR(60)`)
- `target_repr` (`VARCHAR(255)`)
- `details` (`TEXT`)
- `ip_address` (`GENERIC IP`, nullable)
- `timestamp` (`DATETIME`, indexé)

## 3. Migrations existantes

- `0001_initial.py` : Création initiale de l'ensemble des modèles.
- `0002_parkingticket_has_infraction_and_more.py` : Ajout des champs d'infraction (`has_infraction`, `infraction_type`, `infraction_reason`, `infraction_fine`, `parking_fee`), mise à jour de `amount_due` et ajout de l'action d'audit `INFRACTION_CONSTATEE`.
