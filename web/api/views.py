from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework import generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from django.db.models import Q

from web.audit import log_activity
from web.models import ChurchEvent
from .permissions import PublicReadPastorWrite
from .serializers import ChurchEventSerializer


@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request):
    """Simple discovery page for the public API."""
    return Response({
        "agenda": request.build_absolute_uri("/api/agenda/"),
    })


class AgendaListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ChurchEventSerializer
    permission_classes = (PublicReadPastorWrite,)
    authentication_classes = (SessionAuthentication, BasicAuthentication)
    def get_queryset(self):
        queryset = ChurchEvent.objects.filter(is_published=True).filter(
            Q(date__gte=timezone.now()) | Q(repeat_weekly=True)
        )
        for parameter, lookup in (("desde", "date__date__gte"), ("hasta", "date__date__lte")):
            value = self.request.query_params.get(parameter)
            if value:
                parsed = parse_date(value)
                if not parsed:
                    raise ValidationError({parameter: "Usa el formato AAAA-MM-DD."})
                queryset = queryset.filter(**{lookup: parsed})
        search = self.request.query_params.get("buscar", "").strip()
        if search:
            queryset = queryset.filter(Q(title__icontains=search) | Q(description__icontains=search) | Q(location__icontains=search))
        ordering = self.request.query_params.get("orden", "fecha")
        if ordering in {"fecha", "-fecha", "titulo", "-titulo"}:
            field = {"fecha": "date", "-fecha": "-date", "titulo": "title", "-titulo": "-title"}[ordering]
            queryset = queryset.order_by(field)
        return queryset

    def perform_create(self, serializer):
        event = serializer.save()
        log_activity(self.request.user, "Crear", "Evento", event, f"Creó el evento {event.title}")
