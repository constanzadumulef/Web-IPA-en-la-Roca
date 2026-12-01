ADMIN_ROLE = "Administrador"
PASTOR_ROLE = "Pastor"
LEADER_ROLE = "Líder de equipo"


def user_role(user):
    if user.is_superuser or user.is_staff:
        return ADMIN_ROLE
    if user.groups.filter(name=PASTOR_ROLE).exists():
        return PASTOR_ROLE
    if user.groups.filter(name=LEADER_ROLE).exists():
        return LEADER_ROLE
    return "Sin rol asignado"


def has_role(user, *roles):
    if user.is_superuser or user.is_staff:
        return ADMIN_ROLE in roles
    return user.groups.filter(name__in=roles).exists()
