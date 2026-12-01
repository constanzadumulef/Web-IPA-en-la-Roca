from django.urls import path

from .views import AgendaListCreateAPIView, api_root

app_name = "api"

urlpatterns = [
    path("", api_root, name="root"),
    path("agenda/", AgendaListCreateAPIView.as_view(), name="agenda"),
]
