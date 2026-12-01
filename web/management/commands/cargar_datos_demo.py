from datetime import datetime, time, timedelta
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import BaseCommand, CommandError, call_command
from django.utils import timezone

from web.models import ChurchEvent, LeadershipTeam, SiteContent, TeamProgress
from web.roles import LEADER_ROLE, PASTOR_ROLE

User = get_user_model()


def next_weekly_date(weekday, hour, minute):
    now = timezone.localtime()
    days_until = (weekday - now.weekday()) % 7
    target_day = now.date() + timedelta(days=days_until)
    occurrence = timezone.make_aware(
        datetime.combine(target_day, time(hour, minute)),
        timezone.get_current_timezone(),
    )
    return occurrence if occurrence > now else occurrence + timedelta(days=7)


class Command(BaseCommand):
    help = "Crea equipos, avances y reuniones de ejemplo, además de las tres cuentas de evaluación."

    def handle(self, *args, **options):
        demo_password = os.environ.get("IPA_DEMO_PASSWORD", "").strip()
        if not demo_password:
            raise CommandError(
                "Define IPA_DEMO_PASSWORD en tu entorno antes de crear las cuentas de demostración."
            )
        call_command("setup_roles", verbosity=0)
        # Actualiza instalaciones previas que todavía tienen los nombres *_demo.
        for old_name, new_name in (
            ("pastor_demo", "Pastor_IPA"),
            ("lider_demo", "Lider_IPA"),
            ("admin_demo", "admin"),
        ):
            old_user = User.objects.filter(username=old_name).first()
            if old_user and not User.objects.filter(username=new_name).exists():
                old_user.username = new_name
                old_user.save(update_fields=("username",))
        content, _ = SiteContent.objects.get_or_create(pk=1)
        if content.welcome_schedule == "Miércoles · 19:30\nDomingos · 11:00":
            content.welcome_schedule = (
                "Martes · 19:00 · Grupo de oración\n"
                "Miércoles · 19:00 · Reunión\n"
                "Jueves · 18:30 · Ensayo A&A en la Roca\n"
                "Domingos · 11:00 · Reunión y Kids"
            )
            content.save(update_fields=("welcome_schedule",))

        accounts = {}
        for username, group_name, full_name in (
            ("Pastor_IPA", PASTOR_ROLE, "Pastor de demostración"),
            ("Lider_IPA", LEADER_ROLE, "Líder de demostración"),
        ):
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={"first_name": full_name, "email": f"{username}@example.invalid"},
            )
            user.groups.add(Group.objects.get(name=group_name))
            user.set_password(demo_password)
            user.save(update_fields=("password",))
            accounts[group_name] = username

        admin_user, _ = User.objects.get_or_create(
            username="admin",
            defaults={"is_staff": True, "is_superuser": True, "email": "admin@example.invalid"},
        )
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.set_password(demo_password)
        admin_user.save(update_fields=("is_staff", "is_superuser", "password"))
        accounts["Administrador"] = admin_user.username

        LeadershipTeam.objects.filter(
            name="Equipo de bienvenida",
            description="Acompañamos a quienes visitan la iglesia.",
        ).delete()
        ChurchEvent.objects.filter(
            title="Encuentro de bienvenida",
            description="Una reunión de ejemplo para mostrar la agenda y el API.",
        ).delete()

        team_data = (
            ("Activos por Cristo", "Jonathan Pinto, Constanza Dumulef", "Servicio a la comunidad, comunión en hogares y mensaje semanal por WhatsApp."),
            ("A&A en la Roca", "Barbara Olguín, Andrés Guajardo", "Grupo de adoración; ensayos los jueves a las 18:30 e incorporación de nuevas canciones."),
            ("Kids", "Andrea (apellido pendiente)", "Enseñanzas bíblicas para niños los domingos a las 11:00."),
            ("Identidad en Cristo", "", "Equipo de reuniones y actividades para crecer en la vida cristiana."),
            ("Grupo de Ancianos y Viudas", "Jonathan Pinto, Constanza Dumulef", "Acompañamiento a personas mayores y viudas."),
            ("Grupo de Oración", "", "Reunión semanal los martes a las 19:00."),
        )
        teams = {}
        for order, (name, responsible_names, description) in enumerate(team_data, start=1):
            team, _ = LeadershipTeam.objects.get_or_create(name=name)
            team.responsible_names = responsible_names
            team.description = description
            team.order = order
            team.is_active = True
            team.save()
            teams[name] = team

        demo_leader = User.objects.get(username="Lider_IPA")
        teams["Activos por Cristo"].leaders.add(demo_leader)

        progress_data = (
            ("Activos por Cristo", "Visitas de acompañamiento en consultorios", "Organizar salidas para acompañar y compartir con personas en consultorios.", TeamProgress.Status.IN_PROGRESS),
            ("Activos por Cristo", "Encuentros de comunión en los hogares", "Coordinar juntas con hermanos en sus casas; falta acordar fechas.", TeamProgress.Status.IN_PROGRESS),
            ("Activos por Cristo", "Mensaje de la semana por WhatsApp", "Cada semana se coordina a un hermano para compartir una palabra del Señor en el grupo.", TeamProgress.Status.IN_PROGRESS),
            ("Activos por Cristo", "Salida de convivencia al cerro", "Pendiente confirmar fecha, horario, lugar y traslado.", TeamProgress.Status.NOT_COMPLETED),
            ("A&A en la Roca", "Cambio de ensayo semanal al jueves a las 18:30", "El ensayo cambia del viernes al jueves.", TeamProgress.Status.IN_PROGRESS),
            ("A&A en la Roca", "Incorporar canciones nuevas al repertorio", "Canciones propuestas: Al estar ante ti y Unción en el aire.", TeamProgress.Status.IN_PROGRESS),
            ("Kids", "Enseñanzas bíblicas dominicales", "Realizar reuniones de enseñanza para niños los domingos a las 11:00.", TeamProgress.Status.IN_PROGRESS),
            ("Kids", "Organizar temas y materiales de enseñanza", "Preparar el calendario de temas y los materiales para las próximas reuniones.", TeamProgress.Status.IN_PROGRESS),
            ("Identidad en Cristo", "Definir calendario y temas de reuniones", "Falta confirmar actividades, fechas y responsables para registrar avances concretos.", TeamProgress.Status.NOT_COMPLETED),
            ("Grupo de Ancianos y Viudas", "Iniciar llamados de acompañamiento", "Aún no se han iniciado los llamados; falta organizar responsables y contactos.", TeamProgress.Status.NOT_COMPLETED),
            ("Grupo de Oración", "Mantener reunión semanal de oración los martes", "Reunión semanal establecida a las 19:00; falta confirmar el lugar.", TeamProgress.Status.ACHIEVED),
        )
        for team_name, title, description, status in progress_data:
            TeamProgress.objects.get_or_create(
                team=teams[team_name], title=title,
                defaults={"description": description, "status": status},
            )

        weekly_events = (
            ("Reunión", 2, 19, 0, "Reunión semanal de los miércoles."),
            ("Reunión", 6, 11, 0, "Reunión semanal de los domingos."),
            ("Ensayo de adoración · A&A en la Roca", 3, 18, 30, "Ensayo semanal del grupo de adoración. Repertorio en preparación: Al estar ante ti y Unción en el aire."),
            ("Enseñanza bíblica para niños · Kids", 6, 11, 0, "Enseñanza dominical de Kids, a las 11:00."),
            ("Reunión de oración · Grupo de Oración", 1, 19, 0, "Reunión semanal los martes a las 19:00. Lugar pendiente de confirmar."),
        )
        for title, weekday, hour, minute, description in weekly_events:
            event = next((
                candidate for candidate in ChurchEvent.objects.filter(title=title, repeat_weekly=True)
                if timezone.localtime(candidate.date).weekday() == weekday
            ), None)
            if event is None:
                ChurchEvent.objects.create(
                    title=title,
                    date=next_weekly_date(weekday, hour, minute),
                    repeat_weekly=True,
                    description=description,
                    is_published=True,
                )
            else:
                event.description = description
                event.is_published = True
                event.save(update_fields=("description", "is_published"))

        self.stdout.write(self.style.SUCCESS("Datos de IPA listos: seis equipos, avances y agenda semanal."))
        for role, username in accounts.items():
            self.stdout.write(f"{role}: {username} · clave configurada en IPA_DEMO_PASSWORD")
