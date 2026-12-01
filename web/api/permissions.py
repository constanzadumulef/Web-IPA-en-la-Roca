from rest_framework.permissions import BasePermission, SAFE_METHODS

from web.roles import PASTOR_ROLE


class PublicReadPastorWrite(BasePermission):
    """Agenda visible para todos; solo administración y Pastor pueden crear."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return bool(
            user and user.is_authenticated
            and (user.is_staff or user.is_superuser or user.groups.filter(name=PASTOR_ROLE).exists())
        )
