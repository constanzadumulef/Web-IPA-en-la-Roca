import csv
from copy import copy
from datetime import timedelta
from io import BytesIO
from html import escape

from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .audit import log_activity
from .forms import MemberRegistrationForm, PersonalNoteForm, PrayerRequestForm, ProgressStatusForm, UserProfileForm
from .models import (
    ActivityLog,
    ChurchEvent,
    ChurchMilestone,
    CommunityMoment,
    LeadershipTeam,
    PersonalNote,
    SiteContent,
    TeamProgress,
)
from .roles import LEADER_ROLE, PASTOR_ROLE, has_role, user_role


def _site_content():
    content = SiteContent.objects.first()
    return content if content else SiteContent(pk=1)


def _portal_member(user):
    return has_role(user, PASTOR_ROLE, LEADER_ROLE)


def _report_access(user):
    return user.is_staff or has_role(user, PASTOR_ROLE)


def _upcoming_event_occurrences():
    now = timezone.now()
    horizon = now + timedelta(days=365)
    upcoming_events = []
    for event in ChurchEvent.objects.filter(is_published=True).order_by("date"):
        if event.repeat_weekly:
            occurrence = event.date
            if occurrence < now:
                weeks = (now - occurrence).days // 7
                occurrence += timedelta(weeks=weeks)
                while occurrence < now:
                    occurrence += timedelta(days=7)
            while occurrence <= horizon:
                item = copy(event)
                item.date = occurrence
                upcoming_events.append(item)
                occurrence += timedelta(days=7)
        elif now <= event.date <= horizon:
            upcoming_events.append(event)
    upcoming_events.sort(key=lambda event: event.date)
    return upcoming_events


def index(request):
    site = _site_content()
    context = {
        "site": site,
        "daily_word_visible": site.daily_word_enabled and site.daily_word_date == timezone.localdate(),
        "moments": CommunityMoment.objects.filter(is_active=True),
        "events": _upcoming_event_occurrences(),
    }
    return render(request, "web/home.html", context)


def nosotros(request):
    site = _site_content()
    context = {
        "site": site,
        "milestones": ChurchMilestone.objects.filter(is_active=True),
        "valores": [value.strip() for value in site.about_values.splitlines() if value.strip()],
    }
    return render(request, "web/nosotros.html", context)


def kids(request):
    return render(request, "web/kids.html", {"site": _site_content()})


def cantamos_juntos(request):
    return render(request, "web/cantamos_juntos.html", {"site": _site_content()})


def calendar_events(request):
    return render(request, "web/calendar_events.html", {
        "site": _site_content(),
        "events": _upcoming_event_occurrences(),
    })


def templos(request):
    return render(request, "web/templos.html", {"site": _site_content()})


def editorial_francisco(request):
    return render(request, "web/editorial_francisco.html", {"site": _site_content()})


def prayer_request(request):
    form = PrayerRequestForm(request.POST or None)
    submitted = False
    if request.method == "POST" and form.is_valid():
        prayer = form.save()
        log_activity(None, "Recibir", "Solicitud de oración", prayer, "Se recibió una solicitud de oración")
        submitted = True
        form = PrayerRequestForm()
    return render(request, "web/prayer_request.html", {
        "site": _site_content(), "form": form, "submitted": submitted,
    })


def member_registration(request):
    form = MemberRegistrationForm(request.POST or None)
    submitted = False
    if request.method == "POST" and form.is_valid():
        registration = form.save()
        log_activity(None, "Recibir", "Solicitud de membresía", registration, "Se recibió una solicitud de membresía")
        submitted = True
        form = MemberRegistrationForm()
    return render(request, "web/member_registration.html", {
        "site": _site_content(), "form": form, "submitted": submitted,
    })


def portal_login(request):
    if request.user.is_authenticated:
        return redirect("admin:index" if request.user.is_staff else "web:portal_dashboard")
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect("admin:index" if user.is_staff else "web:portal_dashboard")
    return render(request, "web/portal/login.html", {"form": form})


@login_required(login_url="web:portal_login")
def portal_dashboard(request):
    if request.user.is_staff:
        return redirect("admin:index")
    if not _portal_member(request.user):
        return HttpResponseForbidden("Esta cuenta necesita el rol Pastor o Líder de equipo.")

    teams = LeadershipTeam.objects.filter(is_active=True)
    is_pastor = has_role(request.user, PASTOR_ROLE)
    is_leader = has_role(request.user, LEADER_ROLE)
    if is_leader and not is_pastor:
        teams = teams.filter(leaders=request.user)
    teams = teams.distinct().prefetch_related("progress_items")
    progress = TeamProgress.objects.filter(team__in=teams)
    summary = progress.aggregate(
        total=Count("id"),
        achieved=Count("id", filter=Q(status=TeamProgress.Status.ACHIEVED)),
        in_progress=Count("id", filter=Q(status=TeamProgress.Status.IN_PROGRESS)),
        not_completed=Count("id", filter=Q(status=TeamProgress.Status.NOT_COMPLETED)),
    )
    summary["percent"] = round(summary["achieved"] * 100 / summary["total"]) if summary["total"] else 0

    recent_activity = ActivityLog.objects.select_related("actor").exclude(model_name="Nota privada")
    if is_leader and not is_pastor:
        recent_activity = recent_activity.filter(
            model_name="Avance de equipo", object_id__in=progress.values("pk")
        )
    context = {
        "teams": teams,
        "summary": summary,
        "notes": PersonalNote.objects.filter(owner=request.user),
        "note_form": PersonalNoteForm(),
        "role_label": user_role(request.user),
        "can_update_progress": is_leader or is_pastor,
        "can_view_reports": is_pastor,
        "recent_activity": recent_activity[:8],
    }
    return render(request, "web/portal/dashboard.html", context)


@login_required(login_url="web:portal_login")
@require_POST
def portal_progress_update(request, progress_id):
    if not _portal_member(request.user) or request.user.is_staff:
        return HttpResponseForbidden("No tienes permiso para cambiar este avance.")
    item = get_object_or_404(TeamProgress.objects.select_related("team"), pk=progress_id)
    if not has_role(request.user, PASTOR_ROLE) and not item.team.leaders.filter(pk=request.user.pk).exists():
        return HttpResponseForbidden("Solo puedes actualizar los avances de tu equipo asignado.")
    form = ProgressStatusForm(request.POST, instance=item)
    if form.is_valid():
        form.save()
        log_activity(request.user, "Modificar", "Avance de equipo", item, f"Actualizó el estado de {item.title}")
        messages.success(request, "El avance del equipo se actualizó.")
    else:
        messages.error(request, "Revisa el estado y el detalle. Si no se concretó, explica el motivo.")
    return redirect("web:portal_dashboard")


@login_required(login_url="web:portal_login")
@require_POST
def portal_note_create(request):
    if not _portal_member(request.user) or request.user.is_staff:
        return HttpResponseForbidden("No tienes permiso para guardar notas del equipo.")
    form = PersonalNoteForm(request.POST)
    if form.is_valid():
        note = form.save(commit=False)
        note.owner = request.user
        note.save()
        log_activity(request.user, "Crear", "Nota privada", note, "Guardó una nota privada")
        messages.success(request, "Tu nota privada quedó guardada.")
    else:
        messages.error(request, "Revisa el título y el contenido de la nota.")
    return redirect("web:portal_dashboard")


@login_required(login_url="web:portal_login")
def portal_note_edit(request, note_id):
    if not _portal_member(request.user) or request.user.is_staff:
        return HttpResponseForbidden("No tienes permiso para editar notas del equipo.")
    note = get_object_or_404(PersonalNote, pk=note_id, owner=request.user)
    form = PersonalNoteForm(request.POST or None, instance=note)
    if request.method == "POST" and form.is_valid():
        form.save()
        log_activity(request.user, "Modificar", "Nota privada", note, "Actualizó una nota privada")
        messages.success(request, "Tu nota privada se actualizó.")
        return redirect("web:portal_dashboard")
    return render(request, "web/portal/note_form.html", {"form": form, "note": note})


@login_required(login_url="web:portal_login")
@require_POST
def portal_note_delete(request, note_id):
    if not _portal_member(request.user) or request.user.is_staff:
        return HttpResponseForbidden("No tienes permiso para eliminar notas del equipo.")
    note = get_object_or_404(PersonalNote, pk=note_id, owner=request.user)
    note.delete()
    log_activity(request.user, "Eliminar", "Nota privada", None, "Eliminó una nota privada")
    messages.success(request, "La nota se eliminó.")
    return redirect("web:portal_dashboard")


@login_required(login_url="web:portal_login")
def portal_profile(request):
    if not (request.user.is_staff or _portal_member(request.user)):
        return HttpResponseForbidden("El perfil requiere una cuenta autorizada de Administración, Pastor o Líder.")
    form = UserProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        log_activity(request.user, "Modificar", "Cuenta", None, "Actualizó sus datos de perfil")
        messages.success(request, "Tus datos se actualizaron.")
        return redirect("web:portal_profile")
    return render(request, "web/portal/profile_form.html", {"form": form, "role_label": user_role(request.user)})


@login_required(login_url="web:portal_login")
def portal_password_change(request):
    if not (request.user.is_staff or _portal_member(request.user)):
        return HttpResponseForbidden("Esta página requiere una cuenta autorizada de Administración, Pastor o Líder.")
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        log_activity(request.user, "Modificar", "Cuenta", None, "Cambió su contraseña")
        messages.success(request, "Tu contraseña se cambió correctamente.")
        return redirect("admin:index" if request.user.is_staff else "web:portal_dashboard")
    return render(request, "web/portal/password_form.html", {"form": form})


@login_required(login_url="web:portal_login")
def activity_history(request):
    if request.user.is_staff or has_role(request.user, PASTOR_ROLE):
        entries = ActivityLog.objects.select_related("actor").exclude(
            model_name__in=("Nota privada", "Solicitud de oración")
        )
    elif has_role(request.user, LEADER_ROLE):
        own_progress = TeamProgress.objects.filter(team__leaders=request.user).values("pk")
        entries = ActivityLog.objects.select_related("actor").filter(
            model_name="Avance de equipo", object_id__in=own_progress
        ).distinct()
    else:
        return HttpResponseForbidden("No tienes permiso para consultar el historial.")
    paginator = Paginator(entries, 25)
    page = paginator.get_page(request.GET.get("pagina"))
    return render(request, "web/portal/history.html", {"page": page, "role_label": user_role(request.user)})


@login_required(login_url="web:portal_login")
def reports(request):
    if not _report_access(request.user):
        return HttpResponseForbidden("Los reportes están disponibles para Administración y Pastor.")
    try:
        start, end, team_id, status, progress_rows, event_rows = _filtered_report_rows(request)
    except ValueError as error:
        return HttpResponseBadRequest(str(error))

    progress_summary = progress_rows.aggregate(
        total=Count("id"),
        achieved=Count("id", filter=Q(status=TeamProgress.Status.ACHIEVED)),
        in_progress=Count("id", filter=Q(status=TeamProgress.Status.IN_PROGRESS)),
        not_completed=Count("id", filter=Q(status=TeamProgress.Status.NOT_COMPLETED)),
    )
    return render(request, "web/portal/reports.html", {
        "teams": LeadershipTeam.objects.order_by("name"),
        "statuses": TeamProgress.Status.choices,
        "start": start.isoformat() if start else "",
        "end": end.isoformat() if end else "",
        "team_id": team_id,
        "status": status,
        "progress_rows": progress_rows,
        "event_rows": event_rows,
        "progress_summary": progress_summary,
        "event_count": len(event_rows),
        "report_formats": (("csv", "CSV"), ("xlsx", "Excel"), ("pdf", "PDF")),
    })


def _csv_value(value):
    text = "" if value is None else str(value)
    if text.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def _filtered_report_rows(request):
    start = parse_date(request.GET.get("desde", "")) if request.GET.get("desde") else None
    end = parse_date(request.GET.get("hasta", "")) if request.GET.get("hasta") else None
    if request.GET.get("desde") and start is None:
        raise ValueError("El filtro desde debe usar AAAA-MM-DD.")
    if request.GET.get("hasta") and end is None:
        raise ValueError("El filtro hasta debe usar AAAA-MM-DD.")
    if start and end and start > end:
        raise ValueError("La fecha desde debe ser anterior o igual a hasta.")

    team_id = request.GET.get("equipo", "")
    if team_id and not team_id.isdigit():
        raise ValueError("El filtro de equipo debe ser un número.")
    status = request.GET.get("estado", "")
    if status and status not in dict(TeamProgress.Status.choices):
        raise ValueError("Estado de avance desconocido.")

    progress_rows = TeamProgress.objects.select_related("team").order_by("team__name", "order", "title")
    event_rows = ChurchEvent.objects.order_by("date", "title")
    if team_id:
        progress_rows = progress_rows.filter(team_id=team_id)
    if status:
        progress_rows = progress_rows.filter(status=status)
    if start:
        progress_rows = progress_rows.filter(updated_at__date__gte=start)
        event_rows = event_rows.filter(date__date__gte=start)
    if end:
        progress_rows = progress_rows.filter(updated_at__date__lte=end)
        event_rows = event_rows.filter(date__date__lte=end)
    return start, end, team_id, status, progress_rows, list(event_rows)


@login_required(login_url="web:portal_login")
def report_export(request, report_type, export_format):
    if not _report_access(request.user):
        return HttpResponseForbidden("Los reportes están disponibles para Administración y Pastor.")
    if report_type not in {"avances", "agenda"} or export_format not in {"csv", "xlsx", "pdf"}:
        return HttpResponseBadRequest("Tipo de reporte desconocido.")

    try:
        start, end, team_id, status, progress_rows, event_rows = _filtered_report_rows(request)
    except ValueError as error:
        return HttpResponseBadRequest(str(error))

    if report_type == "avances":
        header = ("Equipo", "Avance", "Estado", "Detalle", "Fecha objetivo", "Última actualización")
        data = [(
                row.team.name, row.title, row.get_status_display(), row.description,
                row.target_date, timezone.localtime(row.updated_at).strftime("%Y-%m-%d %H:%M"),
            ) for row in progress_rows]
    else:
        header = ("Evento", "Fecha y hora", "Lugar", "Publicado", "Descripción", "Enlace")
        data = [(
                row.title, timezone.localtime(row.date).strftime("%Y-%m-%d %H:%M"),
                row.location, "Sí" if row.is_published else "No", row.description, row.link,
            ) for row in event_rows]

    filename = f"ipa-{report_type}.{export_format}"
    if export_format == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response.write("\ufeff")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        writer = csv.writer(response)
        writer.writerow(header)
        writer.writerows(tuple(_csv_value(value) for value in row) for row in data)
        return response

    if export_format == "xlsx":
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Avances" if report_type == "avances" else "Agenda"
        sheet.append(header)
        for row in data:
            sheet.append([_csv_value(value) for value in row])
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="554235")
        for column in sheet.columns:
            column_letter = column[0].column_letter
            width = min(max(max(len(str(cell.value or "")) for cell in column) + 2, 12), 48)
            sheet.column_dimensions[column_letter].width = width
        output = BytesIO()
        workbook.save(output)
        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    else:
        output = BytesIO()
        document = SimpleDocTemplate(
            output, pagesize=landscape(letter), rightMargin=0.35 * inch,
            leftMargin=0.35 * inch, topMargin=0.45 * inch, bottomMargin=0.45 * inch,
        )
        styles = getSampleStyleSheet()
        body = ParagraphStyle("ReportCell", parent=styles["BodyText"], fontSize=7, leading=9, alignment=TA_LEFT)
        table_data = [[Paragraph(f"<b>{escape(str(value))}</b>", body) for value in header]]
        table_data.extend([
            [Paragraph(escape(str(value or "")).replace("\n", "<br/>"), body) for value in row]
            for row in data
        ])
        available_width = landscape(letter)[0] - 0.7 * inch
        table = Table(
            table_data, repeatRows=1, hAlign="LEFT",
            colWidths=[available_width / len(header)] * len(header),
        )
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#554235")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9D0C5")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F3EE")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        document.build([Paragraph(f"IPA Curicó · Reporte de {escape(report_type)}", styles["Title"]), Spacer(1, 10), table])
        response = HttpResponse(output.getvalue(), content_type="application/pdf")

    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


@login_required(login_url="web:portal_login")
@require_POST
def portal_logout(request):
    logout(request)
    return redirect("web:portal_login")
