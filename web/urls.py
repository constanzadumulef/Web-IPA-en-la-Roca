from django.urls import path
from . import views

app_name = 'web'

urlpatterns = [
    path('', views.index, name='home'),
    path('nosotros/', views.nosotros, name='nosotros'),
    path('kids/', views.kids, name='kids'),
    path('cantamos-juntos/', views.cantamos_juntos, name='cantamos_juntos'),
    path('calendario-eventos/', views.calendar_events, name='calendar_events'),
    path('templos/', views.templos, name='templos'),
    path('editorial/francisco-anabalon/', views.editorial_francisco, name='editorial_francisco'),
    path('oracion/', views.prayer_request, name='prayer_request'),
    path('membresia/', views.member_registration, name='member_registration'),
    path('portal/ingresar/', views.portal_login, name='portal_login'),
    path('portal/', views.portal_dashboard, name='portal_dashboard'),
    path('portal/perfil/', views.portal_profile, name='portal_profile'),
    path('portal/contrasena/', views.portal_password_change, name='portal_password_change'),
    path('portal/historial/', views.activity_history, name='activity_history'),
    path('portal/reportes/', views.reports, name='reports'),
    path('portal/reportes/<str:report_type>.<str:export_format>', views.report_export, name='report_export'),
    path('portal/avances/<int:progress_id>/actualizar/', views.portal_progress_update, name='portal_progress_update'),
    path('portal/notas/nueva/', views.portal_note_create, name='portal_note_create'),
    path('portal/notas/<int:note_id>/editar/', views.portal_note_edit, name='portal_note_edit'),
    path('portal/notas/<int:note_id>/eliminar/', views.portal_note_delete, name='portal_note_delete'),
    path('portal/salir/', views.portal_logout, name='portal_logout'),
]
