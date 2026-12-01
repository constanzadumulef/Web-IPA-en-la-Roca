from django.contrib import admin
from django import forms
from django.http import HttpResponseRedirect
from django.urls import reverse

from .models import (
    ChurchEvent,
    ChurchMilestone,
    CommunityMoment,
    LeadershipTeam,
    ActivityLog,
    MemberRegistration,
    PrayerRequest,
    SiteAppearance,
    SiteContent,
    TeamProgress,
)
from .audit import log_activity


admin.site.site_header = "IPA Curicó · Administración"
admin.site.site_title = "Administración IPA"
admin.site.index_title = "Gestiona el contenido de la iglesia"


class ActivityTrackedAdmin(admin.ModelAdmin):
    list_per_page = 20

    def save_model(self, request, obj, form, change):
        created = obj._state.adding
        super().save_model(request, obj, form, change)
        log_activity(
            request.user,
            "Crear" if created else "Modificar",
            str(obj._meta.verbose_name),
            obj,
            f"{'Creó' if created else 'Modificó'}: {obj}",
        )

    def delete_model(self, request, obj):
        label = str(obj)
        model_name = str(obj._meta.verbose_name)
        super().delete_model(request, obj)
        log_activity(request.user, "Eliminar", model_name, obj, f"Eliminó: {label}")

    def delete_queryset(self, request, queryset):
        deleted = [(obj._meta.verbose_name, str(obj), obj.pk) for obj in queryset]
        super().delete_queryset(request, queryset)
        for model_name, label, object_id in deleted:
            log_activity(request.user, "Eliminar", str(model_name), None, f"Eliminó el registro {object_id}: {label}")

# Deja las solicitudes de oración al alcance apenas se abre el administrador.
_get_app_list = admin.site.get_app_list


def _get_app_list_with_prayer_first(request, app_label=None):
    app_list = _get_app_list(request, app_label)
    for app in app_list:
        app["models"].sort(
            key=lambda model: (
                model["object_name"] not in {"SiteAppearance", "PrayerRequest", "MemberRegistration"},
                model["object_name"] != "SiteAppearance",
                model["object_name"] not in {"PrayerRequest", "MemberRegistration"},
                model["name"].casefold(),
            )
        )
    app_list.sort(key=lambda app: (app["app_label"] != "web", app["name"].casefold()))
    return app_list


admin.site.get_app_list = _get_app_list_with_prayer_first


@admin.register(SiteContent)
class SiteContentAdmin(ActivityTrackedAdmin):
    class Form(forms.ModelForm):
        class Meta:
            model = SiteContent
            fields = "__all__"
            widgets = {
                "color_primary": forms.TextInput(attrs={"type": "color"}),
                "color_dark": forms.TextInput(attrs={"type": "color"}),
                "color_background": forms.TextInput(attrs={"type": "color"}),
                "color_text": forms.TextInput(attrs={"type": "color"}),
            }

    form = Form
    fieldsets = (
        ("Identidad y navegación", {"fields": (
            "brand_name", "brand_tagline", "nav_home", "nav_church", "nav_kids",
            "nav_agenda", "nav_contact", "nav_prayer", "login_button", "footer_brand",
            "footer_text", "footer_copyright",
        )}),
        ("Ventana de bienvenida", {"fields": (
            "welcome_enabled", "welcome_title", "welcome_greeting", "welcome_message",
            "welcome_address", "welcome_schedule", "welcome_verse", "welcome_verse_reference",
        )}),
        ("Portada", {"fields": (
            "hero_eyebrow", "hero_title", "hero_description", "hero_button",
            "hero_note", "hero_photo_caption", "hero_image",
        )}),
        ("Frase bíblica", {"fields": (
            "verse_reference", "verse_prefix", "verse_word", "verse_script",
            "verse_quote",
        )}),
        ("Transmisión en vivo", {"fields": (
            "live_title", "live_description", "live_url", "live_embed_url",
            "live_card_button", "live_pending_text",
        )}),
        ("Presentación de la iglesia", {"fields": (
            "intro_eyebrow", "intro_title", "intro_description",
            "intro_link_text", "intro_image", "intro_photo_caption",
        )}),
        ("Vida en comunidad", {"fields": (
            "moments_eyebrow", "moments_title", "moments_description",
        )}),
        ("IPA Kids", {"fields": (
            "kids_eyebrow", "kids_title", "kids_description", "kids_button",
            "kids_image",
        )}),
        ("Alabanza y redes", {"fields": (
            "worship_eyebrow", "worship_title", "worship_description",
            "playlist_title", "playlist_description", "playlist_url",
            "live_card_title", "live_card_description", "instagram_title",
            "instagram_description", "instagram_url",
        )}),
        ("Biblias y palabra de hoy", {"fields": (
            "bible_rvr_download_url", "bible_women_download_url",
            "daily_word_enabled", "daily_word_date", "daily_word_reference",
            "daily_word_text", "daily_word_online_url",
        )}),
        ("Agenda", {"fields": ("events_eyebrow", "events_title", "events_description")}),
        ("Ofrendas", {"fields": (
            "giving_eyebrow", "giving_title", "giving_description", "bank_details",
            "giving_button",
        )}),
        ("Oración", {"fields": (
            "prayer_eyebrow", "prayer_title", "prayer_description",
            "prayer_button",
        )}),
        ("Espacio del equipo", {"fields": ("portal_title", "portal_description")}),
        ("Nuestra historia", {"fields": (
            "about_hero_title", "about_hero_description", "about_intro_eyebrow",
            "about_intro_title", "about_intro_text", "about_mission_title",
            "about_mission_text", "about_vision_title", "about_vision_text",
            "about_values_title", "about_values", "timeline_title", "timeline_empty_text",
        )}),
    )

    def has_add_permission(self, request):
        return not SiteContent.objects.exists() and super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SiteAppearance)
class SiteAppearanceAdmin(ActivityTrackedAdmin):
    class Form(forms.ModelForm):
        class Meta:
            model = SiteAppearance
            fields = (
                "color_primary", "color_dark", "color_background", "color_text",
                "color_header", "color_hero", "color_sections", "color_cards",
                "background_image",
            )
            widgets = {
                "color_primary": forms.TextInput(attrs={"type": "color"}),
                "color_dark": forms.TextInput(attrs={"type": "color"}),
                "color_background": forms.TextInput(attrs={"type": "color"}),
                "color_text": forms.TextInput(attrs={"type": "color"}),
                "color_header": forms.TextInput(attrs={"type": "color"}),
                "color_hero": forms.TextInput(attrs={"type": "color"}),
                "color_sections": forms.TextInput(attrs={"type": "color"}),
                "color_cards": forms.TextInput(attrs={"type": "color"}),
            }

    form = Form
    fieldsets = (
        ("Colores principales", {"fields": (
            "color_primary", "color_dark", "color_background", "color_text",
        )}),
        ("Fondos por sección", {"fields": (
            "color_header", "color_hero", "color_sections", "color_cards",
            "background_image",
        )}),
    )

    def has_add_permission(self, request):
        return not SiteContent.objects.exists() and super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        if SiteContent.objects.exists():
            return HttpResponseRedirect(reverse("admin:web_siteappearance_change", args=(1,)))
        return super().changelist_view(request, extra_context)


@admin.register(CommunityMoment)
class CommunityMomentAdmin(ActivityTrackedAdmin):
    list_display = ("title", "label", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("title", "description", "label")
    fieldsets = (
        ("Texto de la tarjeta", {"fields": ("title", "label", "description")}),
        ("Foto", {"fields": ("image", "fallback_image")}),
        ("Publicación", {"fields": ("order", "is_active")}),
    )


@admin.register(ChurchEvent)
class ChurchEventAdmin(ActivityTrackedAdmin):
    list_display = ("title", "date", "repeat_weekly", "location", "is_published")
    list_filter = ("is_published", "date")
    search_fields = ("title", "description", "location")
    list_editable = ("is_published",)
    date_hierarchy = "date"
    fieldsets = (
        ("Evento", {"fields": ("title", "date", "repeat_weekly", "description")}),
        ("Información", {"fields": ("location", "link", "is_published")}),
    )


@admin.register(PrayerRequest)
class PrayerRequestAdmin(ActivityTrackedAdmin):
    list_display = ("created_at", "name", "contact")
    list_filter = ("created_at",)
    search_fields = ("name", "contact", "message")
    readonly_fields = ("name", "contact", "message", "created_at")
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def delete_model(self, request, obj):
        admin.ModelAdmin.delete_model(self, request, obj)
        log_activity(request.user, "Eliminar", "Solicitud de oración", obj, "Eliminó una solicitud de oración")

    def delete_queryset(self, request, queryset):
        ids = list(queryset.values_list("pk", flat=True))
        admin.ModelAdmin.delete_queryset(self, request, queryset)
        for object_id in ids:
            ActivityLog.objects.create(
                actor=request.user,
                action="Eliminar",
                model_name="Solicitud de oración",
                object_id=str(object_id),
                summary="Eliminó una solicitud de oración",
            )


@admin.register(MemberRegistration)
class MemberRegistrationAdmin(admin.ModelAdmin):
    list_display = ("created_at", "full_name", "email", "phone", "status")
    list_filter = ("status", "created_at")
    search_fields = ("full_name", "email", "phone", "message")
    date_hierarchy = "created_at"
    readonly_fields = ("full_name", "email", "phone", "message", "privacy_consent", "created_at")
    fields = ("full_name", "email", "phone", "message", "privacy_consent", "status", "created_at")

    def has_add_permission(self, request):
        return False

    def save_model(self, request, obj, form, change):
        previous_status = None
        if change:
            previous_status = MemberRegistration.objects.filter(pk=obj.pk).values_list("status", flat=True).first()
        super().save_model(request, obj, form, change)
        if change and previous_status != obj.status:
            log_activity(request.user, "Modificar", "Solicitud de membresía", obj, "Actualizó el estado de una solicitud de membresía")

    def delete_model(self, request, obj):
        object_id = obj.pk
        super().delete_model(request, obj)
        log_activity(request.user, "Eliminar", "Solicitud de membresía", None, f"Eliminó la solicitud de membresía {object_id}")


@admin.register(ChurchMilestone)
class ChurchMilestoneAdmin(ActivityTrackedAdmin):
    list_display = ("year", "title", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("year", "title", "description")


class TeamProgressInline(admin.TabularInline):
    model = TeamProgress
    extra = 1
    fields = ("title", "status", "description", "target_date", "order")


@admin.register(LeadershipTeam)
class LeadershipTeamAdmin(ActivityTrackedAdmin):
    list_display = ("name", "responsible_names", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "responsible_names", "description")
    inlines = (TeamProgressInline,)
    filter_horizontal = ("leaders",)

    def save_formset(self, request, form, formset, change):
        formset.save()
        for instance in formset.new_objects:
            log_activity(request.user, "Crear", "Avance de equipo", instance, f"Creó: {instance.title}")
        for instance, changed_fields in formset.changed_objects:
            log_activity(request.user, "Modificar", "Avance de equipo", instance, f"Modificó: {instance.title}")
        for instance in formset.deleted_objects:
            log_activity(request.user, "Eliminar", "Avance de equipo", None, f"Eliminó el avance {instance.title}")


@admin.register(TeamProgress)
class TeamProgressAdmin(ActivityTrackedAdmin):
    list_display = ("title", "team", "status", "target_date", "updated_at")
    list_editable = ("status",)
    list_filter = ("status", "team")
    search_fields = ("title", "description", "team__name")
    date_hierarchy = "updated_at"


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "model_name", "summary")
    list_filter = ("action", "model_name", "created_at")
    search_fields = ("actor__username", "summary", "model_name")
    date_hierarchy = "created_at"
    list_per_page = 20
    readonly_fields = ("actor", "action", "model_name", "object_id", "summary", "created_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return request.user.is_staff

    def has_change_permission(self, request, obj=None):
        return False


