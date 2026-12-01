from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

from web.models import ActivityLog, ChurchEvent, CommunityMoment, LeadershipTeam, MemberRegistration, PrayerRequest, TeamProgress
from web.roles import LEADER_ROLE, PASTOR_ROLE


class Command(BaseCommand):
    help = "Crea los roles Pastor y Líder de equipo con permisos iniciales seguros."

    def handle(self, *args, **options):
        role_permissions = {
            PASTOR_ROLE: [
                (ChurchEvent, "view"), (ChurchEvent, "add"), (ChurchEvent, "change"),
                (CommunityMoment, "view"), (LeadershipTeam, "view"),
                (TeamProgress, "view"), (PrayerRequest, "view"), (ActivityLog, "view"),
                (MemberRegistration, "view"), (MemberRegistration, "change"),
            ],
            LEADER_ROLE: [
                (LeadershipTeam, "view"), (TeamProgress, "view"),
            ],
        }
        for group_name, entries in role_permissions.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            permissions = []
            for model, action in entries:
                content_type = ContentType.objects.get_for_model(model)
                codename = f"{action}_{model._meta.model_name}"
                permissions.append(Permission.objects.get(content_type=content_type, codename=codename))
            group.permissions.set(permissions)
            self.stdout.write(self.style.SUCCESS(f"Rol listo: {group_name}"))
        self.stdout.write("Los administradores se identifican mediante la cuenta staff/superusuario de Django.")
