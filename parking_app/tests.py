import datetime
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from parking_app.models import (
    CustomUser, ParkingZone, VehicleType, Tariff, ParkingTicket, ActivityLog
)
from parking_app.utils import generate_ticket_number

class ParkingSystemMunicipalTests(TestCase):
    """
    Tests officiels validant le respect du cahier des charges de la Mairie de Bujumbura :
    - Rôles et Isolation des Données (Data Scoping RBAC par Zone)
    - Gestion des Infractions et calcul automatique de l'amende forfaitaire de 50 000 BIF
    - Traçabilité (ActivityLog / Audit Trail)
    - CRUD & calculs de tarification dynamique en BIF
    - Rapports et PDF
    """

    def setUp(self):
        self.client = Client()

        # 1. Zones de parking municipales
        self.zone_rohero = ParkingZone.objects.create(
            name="Rohero",
            code="ROH",
            description="Boulevard de l'Indépendance",
            total_spots=10,
            hourly_rate_default=1000,
            is_active=True
        )

        self.zone_marche = ParkingZone.objects.create(
            name="Marché Central",
            code="MC",
            description="Périmètre commercial",
            total_spots=20,
            hourly_rate_default=1500,
            is_active=True
        )

        # 2. Utilisateurs avec affectation stricte de zone pour agents
        self.admin_user = CustomUser.objects.create_superuser(
            username='admin_test',
            password='password123',
            role='ADMIN',
            badge_id='ADM-001'
        )

        self.agent_user = CustomUser.objects.create_user(
            username='agent_test',
            password='password123',
            role='AGENT',
            assigned_zone=self.zone_rohero,
            badge_id='AGT-001'
        )

        self.agent_marche = CustomUser.objects.create_user(
            username='agent_marche',
            password='password123',
            role='AGENT',
            assigned_zone=self.zone_marche,
            badge_id='AGT-002'
        )

        # 3. Type de véhicule
        self.veh_voiture = VehicleType.objects.create(
            code="VOITURE",
            name="Voiture de tourisme",
            icon_class="fa-car",
            default_hourly_rate=1000,
            default_daily_rate=6000,
            is_active=True
        )

        # 4. Tarif
        self.tariff_hourly = Tariff.objects.create(
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            tariff_type='HOURLY',
            amount_bif=1000,
            grace_period_minutes=15,
            is_active=True
        )

    def test_zone_availability_calculation(self):
        """Vérifie le calcul dynamique des places libres et occupées dans une zone"""
        self.assertEqual(self.zone_rohero.get_occupied_spots(), 0)
        self.assertEqual(self.zone_rohero.get_available_spots(), 10)
        self.assertEqual(self.zone_rohero.get_occupancy_rate(), 0)

        # Création d'un ticket en cours
        ticket = ParkingTicket.objects.create(
            ticket_number=generate_ticket_number(),
            plate_number="RA 1234 B",
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            created_by=self.agent_user,
            status='EN_COURS',
            is_active=True
        )

        self.assertEqual(self.zone_rohero.get_occupied_spots(), 1)
        self.assertEqual(self.zone_rohero.get_available_spots(), 9)
        self.assertEqual(self.zone_rohero.get_occupancy_rate(), 10.0)

    def test_ticket_billing_calculation(self):
        """Vérifie la période de grâce de 15 min et la tarification par heure entamée en BIF"""
        ticket = ParkingTicket.objects.create(
            ticket_number=generate_ticket_number(),
            plate_number="IT 4520 A",
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            created_by=self.agent_user,
            status='EN_COURS',
            is_active=True
        )

        # Simulation 1 : sortie après 10 minutes (période de grâce de 15 min -> 0 BIF)
        simulated_time_10m = ticket.entry_time + datetime.timedelta(minutes=10)
        mins, bill = ticket.calculate_bill(current_time=simulated_time_10m)
        self.assertEqual(mins, 10)
        self.assertEqual(bill, 0)

        # Simulation 2 : sortie après 45 minutes (1 heure entamée -> 1000 BIF)
        simulated_time_45m = ticket.entry_time + datetime.timedelta(minutes=45)
        mins, bill = ticket.calculate_bill(current_time=simulated_time_45m)
        self.assertEqual(mins, 45)
        self.assertEqual(bill, 1000)

        # Simulation 3 : sortie après 2h10 (3 heures entamées -> 3000 BIF)
        simulated_time_2h10 = ticket.entry_time + datetime.timedelta(hours=2, minutes=10)
        mins, bill = ticket.calculate_bill(current_time=simulated_time_2h10)
        self.assertEqual(mins, 130)
        self.assertEqual(bill, 3000)

    def test_authentication_and_audit_trail(self):
        """Vérifie la connexion utilisateur et la création d'une entrée d'audit"""
        response = self.client.post(reverse('login'), {
            'username': 'agent_test',
            'password': 'password123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard'))

        # Vérification dans l'ActivityLog
        log = ActivityLog.objects.filter(user=self.agent_user, action='CONNEXION').first()
        self.assertIsNotNone(log)
        self.assertIn("Connexion", log.details)

    def test_vehicle_entry_flow(self):
        """Vérifie le formulaire d'enregistrement de l'entrée d'un véhicule"""
        self.client.login(username='agent_test', password='password123')

        response = self.client.post(reverse('ticket_entry'), {
            'plate_number': 'ra 9999 c',  # Doit être nettoyé en majuscule
            'vehicle_type': self.veh_voiture.id,
            'zone': self.zone_rohero.id,
        })
        self.assertEqual(response.status_code, 302)

        ticket = ParkingTicket.objects.filter(plate_number='RA 9999 C').first()
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket.status, 'EN_COURS')
        self.assertEqual(ticket.created_by, self.agent_user)
        self.assertTrue(ticket.ticket_number.startswith('BJM-'))

        # Vérification de l'Audit Log pour l'entrée
        audit = ActivityLog.objects.filter(
            action='ENTREE_VEHICULE',
            target_id=str(ticket.id)
        ).first()
        self.assertIsNotNone(audit)

    def test_vehicle_checkout_flow(self):
        """Vérifie la clôture de stationnement, encaissement en BIF et libération de place"""
        # Création préalable du ticket
        entry_time = timezone.now() - datetime.timedelta(hours=2)
        ticket = ParkingTicket.objects.create(
            ticket_number=generate_ticket_number(),
            plate_number="D 5555 A",
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            entry_time=entry_time,
            created_by=self.agent_user,
            status='EN_COURS',
            is_active=True
        )

        self.client.login(username='agent_test', password='password123')

        response = self.client.post(reverse('ticket_checkout', args=[ticket.id]), {
            'payment_method': 'LUMICASH',
            'payment_reference': 'TXN-LUMI-12345',
            'amount_paid': 2000,
        })
        self.assertEqual(response.status_code, 302)

        ticket.refresh_from_db()
        self.assertEqual(ticket.status, 'PAYE')
        self.assertEqual(ticket.closed_by, self.agent_user)
        self.assertEqual(ticket.amount_paid, 2000)
        self.assertEqual(ticket.payment_method, 'LUMICASH')
        self.assertIsNotNone(ticket.exit_time)

        # Vérification Audit Log
        audit = ActivityLog.objects.filter(
            action='SORTIE_PAIEMENT',
            target_id=str(ticket.id)
        ).first()
        self.assertIsNotNone(audit)

    def test_ticket_logical_deactivation(self):
        """Vérifie la désactivation logique avec motif obligatoire"""
        ticket = ParkingTicket.objects.create(
            ticket_number=generate_ticket_number(),
            plate_number="C 7777 B",
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            created_by=self.agent_user,
            status='EN_COURS',
            is_active=True
        )

        self.client.login(username='agent_test', password='password123')

        response = self.client.post(reverse('ticket_deactivate', args=[ticket.id]), {
            'cancellation_reason': 'Erreur de saisie de plaque par l\'agent',
        })
        self.assertEqual(response.status_code, 302)

        ticket.refresh_from_db()
        self.assertFalse(ticket.is_active)
        self.assertEqual(ticket.status, 'ANNULE')
        self.assertEqual(ticket.cancellation_reason, 'Erreur de saisie de plaque par l\'agent')

    def test_admin_access_control(self):
        """Vérifie que les vues sensibles sont réservées à l'administrateur"""
        # Un agent essaie d'accéder à la liste des utilisateurs
        self.client.login(username='agent_test', password='password123')
        resp_agent = self.client.get(reverse('user_list'))
        self.assertEqual(resp_agent.status_code, 302) # Redirigé car refusé

        # L'admin y accède sans problème
        self.client.login(username='admin_test', password='password123')
        resp_admin = self.client.get(reverse('user_list'))
        self.assertEqual(resp_admin.status_code, 200)

    def test_financial_report_and_pdf_export(self):
        """Vérifie le rapport financier des recettes et l'export PDF"""
        # Création d'un ticket payé
        ParkingTicket.objects.create(
            ticket_number=generate_ticket_number(),
            plate_number="RA 0001 A",
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            entry_time=timezone.now() - datetime.timedelta(hours=1),
            exit_time=timezone.now(),
            duration_minutes=60,
            amount_due=1000,
            amount_paid=1000,
            payment_method='ESPECES',
            closed_by=self.admin_user,
            status='PAYE',
            is_active=True
        )

        self.client.login(username='admin_test', password='password123')

        # 1. Vue Web
        resp_web = self.client.get(reverse('report_financial'))
        self.assertEqual(resp_web.status_code, 200)
        self.assertContains(resp_web, "Rohero")
        self.assertContains(resp_web, "BIF")

        # 2. Export PDF
        resp_pdf = self.client.get(reverse('report_financial') + '?export=pdf')
        self.assertEqual(resp_pdf.status_code, 200)
        self.assertEqual(resp_pdf['Content-Type'], 'application/pdf')
        self.assertTrue(len(resp_pdf.content) > 100)

    def test_language_switch_and_i18n(self):
        """Vérifie le sélecteur de langue i18n et les traductions Kirundi et Anglais"""
        self.client.login(username='admin_test', password='password123')

        # 1. Bascule vers le Kirundi (rn)
        resp_switch_rn = self.client.post(reverse('set_language'), {
            'language': 'rn',
            'next': reverse('dashboard')
        })
        self.assertEqual(resp_switch_rn.status_code, 302)

        # Vérification sur le dashboard avec langue Kirundi
        resp_dashboard_rn = self.client.get(reverse('dashboard'))
        self.assertEqual(resp_dashboard_rn.status_code, 200)
        self.assertContains(resp_dashboard_rn, "Ikibaho Nyamukuru")

        # 2. Bascule vers l'Anglais (en)
        resp_switch_en = self.client.post(reverse('set_language'), {
            'language': 'en',
            'next': reverse('dashboard')
        })
        self.assertEqual(resp_switch_en.status_code, 302)

        # Vérification sur le dashboard avec langue Anglais
        resp_dashboard_en = self.client.get(reverse('dashboard'))
        self.assertEqual(resp_dashboard_en.status_code, 200)
        self.assertContains(resp_dashboard_en, "Dashboard")

    def test_infraction_automatic_fine_50000_bif(self):
        """Vérifie qu'en cas d'infraction, l'amende forfaitaire de 50 000 BIF est automatiquement ajoutée"""
        entry_time = timezone.now() - datetime.timedelta(hours=1)
        ticket = ParkingTicket.objects.create(
            ticket_number=generate_ticket_number(),
            plate_number="D 9999 A",
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            entry_time=entry_time,
            created_by=self.agent_user,
            status='EN_COURS',
            is_active=True
        )

        self.client.login(username='agent_test', password='password123')

        # Clôture avec infraction constatée (Ticket Perdu)
        # Frais de stationnement de base : 1000 BIF
        # Amende forfaitaire : +50 000 BIF -> Total dû : 51 000 BIF
        response = self.client.post(reverse('ticket_checkout', args=[ticket.id]), {
            'payment_method': 'ESPECES',
            'amount_paid': 51000,
            'has_infraction': 'on',
            'infraction_type': 'TICKET_PERDU',
            'infraction_reason': 'Conducteur a déclaré avoir égaré son ticket',
        })
        self.assertEqual(response.status_code, 302)

        ticket.refresh_from_db()
        self.assertTrue(ticket.has_infraction)
        self.assertEqual(ticket.infraction_type, 'TICKET_PERDU')
        self.assertEqual(ticket.infraction_fine, 50000)
        self.assertEqual(ticket.parking_fee, 1000)
        self.assertEqual(ticket.amount_due, 51000)
        self.assertEqual(ticket.amount_paid, 51000)
        self.assertEqual(ticket.status, 'PAYE')

        # Vérification de l'Audit Log avec l'action INFRACTION_CONSTATEE
        audit = ActivityLog.objects.filter(
            action='INFRACTION_CONSTATEE',
            target_id=str(ticket.id)
        ).first()
        self.assertIsNotNone(audit)
        self.assertIn("50 000 BIF", audit.details)

    def test_agent_zone_isolation_rbac(self):
        """
        Vérifie l'isolation stricte des données entre les zones (RBAC) :
        - L'agent Rohero ne peut voir ni modifier les tickets du Marché Central.
        - L'administrateur peut superviser et clôturer n'importe quel ticket de n'importe quelle zone.
        """
        # Ticket dans la zone Marché Central
        ticket_marche = ParkingTicket.objects.create(
            ticket_number=generate_ticket_number(),
            plate_number="MC 8888 A",
            vehicle_type=self.veh_voiture,
            zone=self.zone_marche,
            created_by=self.agent_marche,
            status='EN_COURS',
            is_active=True
        )

        # 1. L'agent de Rohero essaie d'accéder au ticket du Marché Central -> Refus 404 (isolation stricte)
        self.client.login(username='agent_test', password='password123')
        resp_detail = self.client.get(reverse('ticket_detail', args=[ticket_marche.id]))
        self.assertEqual(resp_detail.status_code, 404)

        resp_checkout = self.client.get(reverse('ticket_checkout', args=[ticket_marche.id]))
        self.assertEqual(resp_checkout.status_code, 404)

        # La liste des tickets de l'agent Rohero ne contient PAS le ticket du Marché Central
        resp_list = self.client.get(reverse('ticket_list'))
        self.assertEqual(resp_list.status_code, 200)
        self.assertNotContains(resp_list, "MC 8888 A")

        # 2. L'agent du Marché Central y accède parfaitement
        self.client.login(username='agent_marche', password='password123')
        resp_detail_marche = self.client.get(reverse('ticket_detail', args=[ticket_marche.id]))
        self.assertEqual(resp_detail_marche.status_code, 200)
        self.assertContains(resp_detail_marche, "MC 8888 A")

        # 3. L'administrateur municipal a un accès global consolidé
        self.client.login(username='admin_test', password='password123')
        resp_admin_list = self.client.get(reverse('ticket_list'))
        self.assertEqual(resp_admin_list.status_code, 200)
        self.assertContains(resp_admin_list, "MC 8888 A")


class SecurityAndComprehensiveWorkflowTests(TestCase):
    """
    Tests complémentaires de sécurité, d'authentification (identifiant & matricule),
    de protection des routes, de déconnexion POST et des workflows CRUD complets.
    """

    def setUp(self):
        self.client = Client()
        self.zone_rohero = ParkingZone.objects.create(
            name="Rohero",
            code="ROH",
            total_spots=2,
            hourly_rate_default=1000,
            is_active=True
        )
        self.zone_centre = ParkingZone.objects.create(
            name="Centre-Ville",
            code="CV",
            total_spots=10,
            hourly_rate_default=1000,
            is_active=True
        )
        self.admin = CustomUser.objects.create_superuser(
            username='admin_sec',
            password='StrongPassword99',
            role='ADMIN',
            badge_id='ADM-BJM-001'
        )
        self.agent_rohero = CustomUser.objects.create_user(
            username='agent_rohero',
            password='AgentPassword99',
            role='AGENT',
            badge_id='AGT-ROH-01',
            assigned_zone=self.zone_rohero
        )
        self.agent_centre = CustomUser.objects.create_user(
            username='agent_centre',
            password='AgentPassword99',
            role='AGENT',
            badge_id='AGT-CV-02',
            assigned_zone=self.zone_centre
        )
        self.inactive_agent = CustomUser.objects.create_user(
            username='agent_inactif',
            password='AgentPassword99',
            role='AGENT',
            badge_id='AGT-OFF-99',
            assigned_zone=self.zone_centre,
            is_active=False
        )
        self.veh_voiture = VehicleType.objects.create(
            code="VOITURE",
            name="Voiture de tourisme",
            default_hourly_rate=1000,
            default_daily_rate=6000,
            is_active=True
        )

    def test_login_page_exposes_no_credentials(self):
        """La page de connexion ne doit exposer aucun identifiant ni mot de passe."""
        resp = self.client.get(reverse('login'))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        for forbidden in ('admin123', 'agent123', 'agent_rohero', 'agent_centre', 'pré-configurés'):
            self.assertNotIn(forbidden, html)
        self.assertContains(resp, 'Se connecter')
        self.assertContains(resp, 'personnel autorisé')

    def test_login_with_username_and_matricule_for_all_roles(self):
        """Connexion fonctionnelle par identifiant ou matricule pour admin et agents."""
        # Admin par matricule
        resp = self.client.post(reverse('login'), {
            'username': 'adm-bjm-001',
            'password': 'StrongPassword99',
        })
        self.assertRedirects(resp, reverse('dashboard'))
        dash_admin = self.client.get(reverse('dashboard'))
        self.assertContains(dash_admin, 'Supervision Consolidée')
        self.client.logout()

        # Agent Rohero par matricule
        resp = self.client.post(reverse('login'), {
            'username': 'AGT-ROH-01',
            'password': 'AgentPassword99',
        })
        self.assertRedirects(resp, reverse('dashboard'))
        dash_roh = self.client.get(reverse('dashboard'))
        self.assertContains(dash_roh, 'Rohero')
        self.assertNotContains(dash_roh, 'Supervision Consolidée')
        self.client.logout()

        # Agent Centre-Ville par username
        resp = self.client.post(reverse('login'), {
            'username': 'agent_centre',
            'password': 'AgentPassword99',
        })
        self.assertRedirects(resp, reverse('dashboard'))
        dash_cv = self.client.get(reverse('dashboard'))
        self.assertContains(dash_cv, 'Centre-Ville')

    def test_generic_error_on_invalid_or_inactive_login(self):
        """Les échecs (mauvais mot de passe ou compte inactif) affichent le même message générique."""
        resp_bad = self.client.post(reverse('login'), {
            'username': 'admin_sec',
            'password': 'WrongPassword',
        }, follow=True)
        self.assertContains(resp_bad, 'Identifiant ou mot de passe incorrect')

        resp_inactive = self.client.post(reverse('login'), {
            'username': 'agent_inactif',
            'password': 'AgentPassword99',
        }, follow=True)
        self.assertContains(resp_inactive, 'Identifiant ou mot de passe incorrect')
        self.assertNotContains(resp_inactive, 'désactivé')

    def test_logout_requires_post_and_clears_session(self):
        """La déconnexion exige une requête POST (protection CSRF) et détruit la session."""
        self.client.login(username='agent_rohero', password='AgentPassword99')
        resp_get = self.client.get(reverse('logout'))
        self.assertEqual(resp_get.status_code, 405)

        resp_post = self.client.post(reverse('logout'))
        self.assertRedirects(resp_post, reverse('login'))
        # Route protégée inaccessible après déconnexion
        resp_dash = self.client.get(reverse('dashboard'))
        self.assertEqual(resp_dash.status_code, 302)

    def test_anonymous_route_protection(self):
        """Toutes les routes privées redirigent un utilisateur non authentifié vers login."""
        protected_urls = [
            reverse('dashboard'),
            reverse('ticket_list'),
            reverse('ticket_entry'),
            reverse('zone_list'),
            reverse('tariff_list'),
            reverse('user_list'),
            reverse('audit_log_list'),
            reverse('reports_dashboard'),
            reverse('report_financial'),
            reverse('report_daily_traffic'),
            reverse('report_violations'),
            reverse('profile'),
        ]
        for url in protected_urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302, f"Route non protégée : {url}")
            self.assertIn(reverse('login'), resp['Location'])

    def test_agent_restricted_from_admin_modules(self):
        """Un agent ne peut accéder ni à l'audit global, ni aux utilisateurs, ni au CRUD zones/tarifs."""
        self.client.login(username='agent_rohero', password='AgentPassword99')
        for url in [
            reverse('user_list'),
            reverse('user_create'),
            reverse('zone_create'),
            reverse('tariff_create'),
            reverse('audit_log_list'),
        ]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302, f"Accès admin non bloqué pour : {url}")

        resp_api = self.client.get(reverse('api_dashboard_chart_data'))
        self.assertEqual(resp_api.status_code, 403)

    def test_user_zone_tariff_crud_and_post_toggles(self):
        """Vérifie le CRUD administrateur pour utilisateurs, zones et tarifs, et les toggles POST."""
        self.client.login(username='admin_sec', password='StrongPassword99')

        # Création utilisateur
        resp_u = self.client.post(reverse('user_create'), {
            'username': 'nouvel_agent',
            'first_name': 'Eric',
            'last_name': 'Ndayishimiye',
            'email': 'eric@mairie.bi',
            'role': 'AGENT',
            'badge_id': 'agt-cv-09',
            'phone': '+257 79 000 111',
            'assigned_zone': self.zone_centre.id,
            'is_active': 'on',
            'password': 'SecurePass2026!',
            'confirm_password': 'SecurePass2026!',
        })
        self.assertRedirects(resp_u, reverse('user_list'))
        created_u = CustomUser.objects.get(username='nouvel_agent')
        self.assertEqual(created_u.badge_id, 'AGT-CV-09')

        # Toggle statut utilisateur exige POST
        self.assertEqual(self.client.get(reverse('user_toggle_status', args=[created_u.id])).status_code, 405)
        self.client.post(reverse('user_toggle_status', args=[created_u.id]))
        created_u.refresh_from_db()
        self.assertFalse(created_u.is_active)

        # Création zone & toggle POST
        resp_z = self.client.post(reverse('zone_create'), {
            'name': 'Kamenge',
            'code': 'kam',
            'description': 'Parking Nord',
            'total_spots': 30,
            'hourly_rate_default': 1000,
            'is_active': 'on',
        })
        self.assertRedirects(resp_z, reverse('zone_list'))
        zone_kam = ParkingZone.objects.get(code='KAM')
        self.assertEqual(self.client.get(reverse('zone_toggle_status', args=[zone_kam.id])).status_code, 405)
        self.client.post(reverse('zone_toggle_status', args=[zone_kam.id]))
        zone_kam.refresh_from_db()
        self.assertFalse(zone_kam.is_active)

        # Création tarif
        resp_t = self.client.post(reverse('tariff_create'), {
            'vehicle_type': self.veh_voiture.id,
            'zone': zone_kam.id,
            'tariff_type': 'HOURLY',
            'amount_bif': 1200,
            'grace_period_minutes': 15,
            'max_daily_cap_bif': 7000,
            'is_active': 'on',
        })
        self.assertRedirects(resp_t, reverse('tariff_list'))
        self.assertTrue(Tariff.objects.filter(zone=zone_kam, amount_bif=1200).exists())

    def test_checkout_rejects_underpayment_and_reports_handle_bad_params(self):
        """Vérifie le rejet d'un encaissement insuffisant et la robustesse des filtres de rapports."""
        ticket = ParkingTicket.objects.create(
            ticket_number=generate_ticket_number(),
            plate_number="RA 1111 Z",
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            entry_time=timezone.now() - datetime.timedelta(hours=2),
            created_by=self.agent_rohero,
            status='EN_COURS',
            is_active=True
        )
        self.client.login(username='agent_rohero', password='AgentPassword99')

        # Tentative de sous-paiement (500 BIF pour 2000 BIF dus)
        resp_under = self.client.post(reverse('ticket_checkout', args=[ticket.id]), {
            'payment_method': 'ESPECES',
            'amount_paid': 500,
        })
        self.assertEqual(resp_under.status_code, 200)
        ticket.refresh_from_db()
        self.assertEqual(ticket.status, 'EN_COURS')

        # Rapports avec paramètres invalides ne doivent pas lever d'erreur 500
        self.assertEqual(
            self.client.get(reverse('report_daily_traffic') + '?start_date=bad&end_date=2026-99-99').status_code,
            200
        )
        self.assertEqual(
            self.client.get(reverse('report_violations') + '?hours=invalid').status_code,
            200
        )

    def test_shared_data_same_zone_and_admin_isolation(self):
        """Deux agents d'une même zone et l'admin partagent les tickets de la zone ; un autre agent est bloqué."""
        agent_rohero_2 = CustomUser.objects.create_user(
            username='agent_rohero_2',
            password='AgentPassword99',
            role='AGENT',
            badge_id='AGT-ROH-02',
            assigned_zone=self.zone_rohero
        )
        # Agent 1 enregistre une entrée dans Rohero
        self.client.login(username='agent_rohero', password='AgentPassword99')
        self.client.post(reverse('ticket_entry'), {
            'plate_number': 'RA 7700 B',
            'vehicle_type': self.veh_voiture.id,
            'zone': self.zone_rohero.id,
        })
        ticket = ParkingTicket.objects.get(plate_number='RA 7700 B')
        self.client.logout()

        # Agent 2 (même zone Rohero) peut consulter le ticket partagé
        self.client.login(username='agent_rohero_2', password='AgentPassword99')
        resp_2 = self.client.get(reverse('ticket_detail', args=[ticket.id]))
        self.assertEqual(resp_2.status_code, 200)
        self.assertContains(resp_2, 'RA 7700 B')
        self.client.logout()

        # Agent Centre-Ville (autre zone) est refusé (404)
        self.client.login(username='agent_centre', password='AgentPassword99')
        self.assertEqual(self.client.get(reverse('ticket_detail', args=[ticket.id])).status_code, 404)
        self.client.logout()

        # Administrateur peut consulter et clôturer le ticket
        self.client.login(username='admin_sec', password='StrongPassword99')
        self.assertEqual(self.client.get(reverse('ticket_detail', args=[ticket.id])).status_code, 200)

    def test_user_edit_audit_details_and_search_and_error_cases(self):
        """Vérifie la journalisation des changements de permissions, la recherche multi-modules et les cas d'erreur."""
        from django.contrib.admin.sites import site as admin_site
        log_admin = admin_site._registry[ActivityLog]
        self.assertFalse(log_admin.has_add_permission(None))
        self.assertFalse(log_admin.has_change_permission(None))
        self.assertFalse(log_admin.has_delete_permission(None))

        self.client.login(username='admin_sec', password='StrongPassword99')

        # Changement de rôle + zone sur agent_centre -> tracé dans ActivityLog
        resp_edit = self.client.post(reverse('user_edit', args=[self.agent_centre.id]), {
            'username': 'agent_centre',
            'first_name': 'Aline',
            'last_name': 'Iradukunda',
            'email': 'aline@mairie.bi',
            'role': 'ADMIN',
            'badge_id': 'AGT-CV-02',
            'phone': '+257 79 555 666',
            'assigned_zone': self.zone_rohero.id,
            'is_active': 'on',
        })
        self.assertRedirects(resp_edit, reverse('user_list'))
        audit = ActivityLog.objects.filter(
            action='MODIFICATION',
            target_model='CustomUser',
            target_id=str(self.agent_centre.id)
        ).first()
        self.assertIsNotNone(audit)
        self.assertIn('Rôle: AGENT -> ADMIN', audit.details)
        self.assertIn('Zone: Centre-Ville -> Rohero', audit.details)

        # Recherche dans zones et tarifs
        Tariff.objects.create(
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            tariff_type='HOURLY',
            amount_bif=1000,
            is_active=True
        )
        resp_z_search = self.client.get(reverse('zone_list') + '?q=Rohero')
        self.assertContains(resp_z_search, 'Rohero')
        self.assertNotContains(resp_z_search, 'Centre-Ville')

        resp_t_search = self.client.get(reverse('tariff_list') + '?q=VOITURE&tariff_type=HOURLY')
        self.assertEqual(resp_t_search.status_code, 200)
        self.assertContains(resp_t_search, 'Voiture de tourisme')

        # Rapport hebdomadaire
        resp_traffic = self.client.get(reverse('report_daily_traffic'))
        self.assertContains(resp_traffic, 'Statistiques Hebdomadaires')

        # Cas d'erreur : champs vides, objet inexistant (404), doublon de plaque active
        resp_empty_entry = self.client.post(reverse('ticket_entry'), {'plate_number': '', 'vehicle_type': '', 'zone': ''})
        self.assertEqual(resp_empty_entry.status_code, 200)
        self.assertEqual(self.client.get(reverse('ticket_detail', args=[999999])).status_code, 404)

        self.client.post(reverse('ticket_entry'), {
            'plate_number': 'RA 5500 X',
            'vehicle_type': self.veh_voiture.id,
            'zone': self.zone_rohero.id,
        })
        resp_dup = self.client.post(reverse('ticket_entry'), {
            'plate_number': 'RA 5500 X',
            'vehicle_type': self.veh_voiture.id,
            'zone': self.zone_rohero.id,
        })
        self.assertEqual(resp_dup.status_code, 200)
        self.assertContains(resp_dup, 'déjà enregistré comme stationné')

    def test_paid_ticket_cannot_be_deactivated_and_pdf_renders(self):
        """Un ticket déjà payé ne peut pas être désactivé et génère correctement son PDF."""
        paid_ticket = ParkingTicket.objects.create(
            ticket_number=generate_ticket_number(),
            plate_number="RA 3333 P",
            vehicle_type=self.veh_voiture,
            zone=self.zone_rohero,
            entry_time=timezone.now() - datetime.timedelta(hours=1),
            exit_time=timezone.now(),
            duration_minutes=60,
            parking_fee=1000,
            amount_due=1000,
            amount_paid=1000,
            created_by=self.agent_rohero,
            closed_by=self.agent_rohero,
            status='PAYE',
            is_active=True
        )
        self.client.login(username='agent_rohero', password='AgentPassword99')
        resp_deact = self.client.post(reverse('ticket_deactivate', args=[paid_ticket.id]), {
            'cancellation_reason': 'Tentative sur ticket payé'
        })
        self.assertRedirects(resp_deact, reverse('ticket_detail', args=[paid_ticket.id]))
        paid_ticket.refresh_from_db()
        self.assertTrue(paid_ticket.is_active)
        self.assertEqual(paid_ticket.status, 'PAYE')

        resp_pdf = self.client.get(reverse('ticket_pdf', args=[paid_ticket.id]))
        self.assertEqual(resp_pdf.status_code, 200)
        self.assertEqual(resp_pdf['Content-Type'], 'application/pdf')




