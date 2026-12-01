from datetime import timedelta
import csv
from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import ChurchEvent, LeadershipTeam, PersonalNote, SiteContent, TeamProgress
from .roles import PASTOR_ROLE


User = get_user_model()


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class PortalAccessTests(TestCase):
    def setUp(self):
        self.pastor = User.objects.create_user(username="pastor_portal", password="PortalTest-42!")
        self.pastor.groups.add(Group.objects.get_or_create(name=PASTOR_ROLE)[0])
        self.other_user = User.objects.create_user(username="another_user", password="PortalTest-43!")
        self.admin = User.objects.create_superuser(
            username="portal_admin", email="admin@example.test", password="PortalTest-44!"
        )

    def test_dashboard_requires_login(self):
        self.assertEqual(self.client.get(reverse("web:portal_login")).status_code, 200)
        response = self.client.get(reverse("web:portal_dashboard"))
        self.assertRedirects(
            response,
            f"{reverse('web:portal_login')}?next={reverse('web:portal_dashboard')}",
            fetch_redirect_response=False,
        )

    def test_pastor_can_log_in_to_the_portal(self):
        response = self.client.post(
            reverse("web:portal_login"),
            {"username": "pastor_portal", "password": "PortalTest-42!"},
        )
        self.assertRedirects(response, reverse("web:portal_dashboard"), fetch_redirect_response=False)
        self.assertEqual(self.client.get(reverse("web:portal_dashboard")).status_code, 200)

    def test_regular_user_cannot_open_django_admin(self):
        self.client.force_login(self.pastor)
        response = self.client.get("/admin/")
        self.assertRedirects(
            response,
            "/admin/login/?next=/admin/",
            fetch_redirect_response=False,
        )

    def test_pastor_can_view_progress_and_private_notes(self):
        team = LeadershipTeam.objects.create(name="Equipo de prueba")
        TeamProgress.objects.create(team=team, title="Actividad realizada", status=TeamProgress.Status.ACHIEVED)
        TeamProgress.objects.create(team=team, title="Actividad pendiente", status=TeamProgress.Status.NOT_COMPLETED)
        own_note = PersonalNote.objects.create(owner=self.pastor, title="Nota propia", body="Texto privado")
        PersonalNote.objects.create(owner=self.other_user, title="Nota ajena", body="No debe mostrarse")

        self.client.force_login(self.pastor)
        response = self.client.get(reverse("web:portal_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Equipo de prueba")
        self.assertContains(response, "Actividad realizada")
        self.assertContains(response, "Actividad pendiente")
        self.assertContains(response, "Nota propia")
        self.assertNotContains(response, "Nota ajena")
        self.assertEqual(response.context["summary"]["achieved"], 1)
        self.assertEqual(response.context["summary"]["not_completed"], 1)
        self.assertContains(response, f"portal/notas/{own_note.pk}/editar/")

    def test_pastor_can_create_edit_and_delete_only_own_notes(self):
        self.client.force_login(self.pastor)
        response = self.client.post(
            reverse("web:portal_note_create"),
            {"title": "Reunión", "body": "Recordar acuerdos"},
        )
        self.assertRedirects(response, reverse("web:portal_dashboard"), fetch_redirect_response=False)
        note = PersonalNote.objects.get(owner=self.pastor, title="Reunión")

        response = self.client.post(
            reverse("web:portal_note_edit", args=(note.pk,)),
            {"title": "Reunión actualizada", "body": "Acuerdos revisados"},
        )
        self.assertRedirects(response, reverse("web:portal_dashboard"), fetch_redirect_response=False)
        note.refresh_from_db()
        self.assertEqual(note.title, "Reunión actualizada")

        other_note = PersonalNote.objects.create(owner=self.other_user, title="Privada", body="Secreta")
        response = self.client.get(reverse("web:portal_note_edit", args=(other_note.pk,)))
        self.assertEqual(response.status_code, 404)

        response = self.client.post(reverse("web:portal_note_delete", args=(note.pk,)))
        self.assertRedirects(response, reverse("web:portal_dashboard"), fetch_redirect_response=False)
        self.assertFalse(PersonalNote.objects.filter(pk=note.pk).exists())

    def test_unassigned_user_cannot_open_the_portal(self):
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(reverse("web:portal_dashboard")).status_code, 403)

    def test_staff_users_are_sent_to_admin_not_portal(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("web:portal_dashboard"))
        self.assertRedirects(response, reverse("admin:index"), fetch_redirect_response=False)

    def test_portal_login_routes_staff_to_admin(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("web:portal_login"))
        self.assertRedirects(response, reverse("admin:index"), fetch_redirect_response=False)

    def test_admin_can_manage_teams_and_progress(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Equipos de liderazgo")
        self.assertContains(response, "Avances de equipos")


class WelcomePopupTests(TestCase):
    def test_homepage_includes_first_visit_welcome_and_visit_details(self):
        response = self.client.get(reverse("web:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="welcome-dialog"')
        self.assertContains(response, "Bienvenida a IPA en la Roca")
        self.assertContains(response, "Estado 131, Curicó")
        self.assertContains(response, "Miércoles · 19:30")
        self.assertContains(response, "Domingos · 11:00")
        self.assertContains(response, "Números 6:24–26")
        self.assertContains(response, "https://www.instagram.com/ipa_roca/")
        self.assertContains(response, "ipaWelcomeDismissed")

    def test_welcome_copy_can_be_edited_from_site_content_admin(self):
        content = SiteContent(pk=1)
        content.save()
        admin_user = User.objects.create_superuser(
            username="welcome_admin", email="welcome@example.test", password="WelcomeTest-42!"
        )
        self.client.force_login(admin_user)

        response = self.client.get(f"/admin/web/sitecontent/{content.pk}/change/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="welcome_title"')
        self.assertContains(response, 'name="welcome_address"')
        self.assertContains(response, 'name="welcome_schedule"')


class AgendaCalendarTests(TestCase):
    def test_calendar_marks_and_lists_only_published_upcoming_events(self):
        event_date = timezone.now() + timedelta(days=20)
        event = ChurchEvent.objects.create(
            title="Encuentro de prueba",
            date=event_date,
            description="Compartiremos en comunidad.",
            location="Estado 131, Curicó",
        )
        ChurchEvent.objects.create(
            title="Evento no publicado",
            date=event_date + timedelta(days=1),
            is_published=False,
        )
        ChurchEvent.objects.create(
            title="Evento pasado",
            date=timezone.now() - timedelta(days=2),
        )

        response = self.client.get(reverse("web:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="calendar-grid"')
        self.assertContains(response, 'id="agenda-event-list"')
        self.assertContains(response, 'data-agenda-title="Encuentro de prueba"')
        self.assertContains(response, f'data-agenda-date="{timezone.localtime(event.date).strftime("%Y-%m-%d")}"')
        self.assertContains(response, "Compartiremos en comunidad.")
        self.assertNotContains(response, "Evento no publicado")
        self.assertNotContains(response, "Evento pasado")
        self.assertContains(response, "agenda.js?v=20261015-1")


class ReportPreviewTests(TestCase):
    def setUp(self):
        pastor_group = Group.objects.get_or_create(name=PASTOR_ROLE)[0]
        self.pastor = User.objects.create_user(username="report_pastor", password="ReportTest-42!")
        self.pastor.groups.add(pastor_group)
        self.client.force_login(self.pastor)
        self.team = LeadershipTeam.objects.create(name="Equipo norte")
        other_team = LeadershipTeam.objects.create(name="Equipo sur")
        self.target_progress = TeamProgress.objects.create(
            team=self.team,
            title="Preparar bienvenida",
            status=TeamProgress.Status.ACHIEVED,
            description="Material listo.",
        )
        TeamProgress.objects.create(
            team=other_team,
            title="Visitar familias",
            status=TeamProgress.Status.IN_PROGRESS,
            description="Coordinando horarios.",
        )
        event_date = timezone.now() + timedelta(days=20)
        ChurchEvent.objects.create(title="Encuentro norte", date=event_date, location="Curicó")

    def test_report_page_shows_filtered_preview_and_summary(self):
        response = self.client.get(reverse("web:reports"), {
            "equipo": self.team.pk,
            "estado": TeamProgress.Status.ACHIEVED,
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Preparar bienvenida")
        self.assertNotContains(response, "Visitar familias")
        self.assertContains(response, "Encuentro norte")
        self.assertEqual(response.context["progress_summary"]["total"], 1)
        self.assertContains(response, "bootstrap@5.3.9")

    def test_download_uses_the_same_team_and_status_filters_as_preview(self):
        response = self.client.get(reverse("web:report_export", args=("avances", "csv")), {
            "equipo": self.team.pk,
            "estado": TeamProgress.Status.ACHIEVED,
        })

        self.assertEqual(response.status_code, 200)
        rows = list(csv.reader(StringIO(response.content.decode("utf-8-sig"))))
        self.assertEqual(len(rows), 2)
        self.assertIn("Preparar bienvenida", rows[1])
        self.assertNotIn("Visitar familias", response.content.decode("utf-8-sig"))

    def test_excel_and_pdf_downloads_have_the_expected_file_formats(self):
        excel = self.client.get(reverse("web:report_export", args=("avances", "xlsx")))
        pdf = self.client.get(reverse("web:report_export", args=("agenda", "pdf")))

        self.assertEqual(excel.status_code, 200)
        self.assertTrue(excel.content.startswith(b"PK"))
        self.assertEqual(pdf.status_code, 200)
        self.assertTrue(pdf.content.startswith(b"%PDF"))

    def test_report_rejects_reversed_date_range(self):
        response = self.client.get(reverse("web:reports"), {
            "desde": "2026-12-10",
            "hasta": "2026-12-01",
        })

        self.assertEqual(response.status_code, 400)
