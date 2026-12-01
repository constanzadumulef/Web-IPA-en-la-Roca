from django import forms
from django.contrib.auth import get_user_model
import re
import unicodedata

from .models import MemberRegistration, PersonalNote, PrayerRequest
from .models import TeamProgress


class PersonalNoteForm(forms.ModelForm):
    class Meta:
        model = PersonalNote
        fields = ("title", "body")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Ej. Reunión del equipo"}),
            "body": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Escribe una nota para ti..."}
            ),
        }


class PrayerRequestForm(forms.ModelForm):
    DISRESPECTFUL_LANGUAGE = re.compile(
        r"\b(?:maldit[oa]s?|conchatumadre|concha tu madre|conchetumare|"
        r"weon(?:es|a|as)?|hueon(?:es|a|as)?|chucha|culia[od]s?|"
        r"puta[sz]?|puto[sz]?|mierda[s]?|ctm|csm)\b"
    )

    class Meta:
        model = PrayerRequest
        fields = ("name", "contact", "message")
        labels = {"contact": "WhatsApp (opcional)"}
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Tu nombre, si quieres"}),
            "contact": forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel", "placeholder": "Tu número de WhatsApp, si quieres"}),
            "message": forms.Textarea(attrs={"rows": 6, "placeholder": "Cuéntanos cómo podemos orar por ti..."}),
        }

    def clean_message(self):
        message = self.cleaned_data["message"]
        normalized = unicodedata.normalize("NFKD", message)
        normalized = normalized.encode("ascii", "ignore").decode("ascii").lower()
        normalized = re.sub(r"[^a-z0-9]+", " ", normalized)
        if self.DISRESPECTFUL_LANGUAGE.search(normalized):
            raise forms.ValidationError(
                "Por políticas de respeto, no podemos enviar una solicitud con insultos o garabatos. "
                "Por favor, edítala e inténtalo de nuevo."
            )
        return message


class MemberRegistrationForm(forms.ModelForm):
    privacy_consent = forms.BooleanField(
        required=True,
        label="Autorizo a la iglesia a usar mis datos para responder esta solicitud.",
    )

    class Meta:
        model = MemberRegistration
        fields = ("full_name", "email", "phone", "message", "privacy_consent")
        labels = {
            "full_name": "Nombre y apellido",
            "email": "Correo electrónico (opcional)",
            "phone": "Teléfono o WhatsApp (opcional)",
            "message": "Cuéntanos brevemente sobre ti (opcional)",
        }
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Tu nombre completo"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "nombre@correo.cl"}),
            "phone": forms.TelInput(attrs={"autocomplete": "tel", "inputmode": "tel", "placeholder": "+56 9 ..."}),
            "message": forms.Textarea(attrs={"rows": 4, "placeholder": "Si quieres, cuéntanos cómo conociste la iglesia o qué te gustaría compartir."}),
        }

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get("email") and not cleaned_data.get("phone"):
            raise forms.ValidationError("Indica un correo o un teléfono para que podamos contactarte.")
        return cleaned_data


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ("first_name", "last_name", "email")
        labels = {"first_name": "Nombre", "last_name": "Apellido", "email": "Correo electrónico"}
        widgets = {
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }


class ProgressStatusForm(forms.ModelForm):
    class Meta:
        model = TeamProgress
        fields = ("status", "description")
        labels = {"status": "Estado", "description": "Detalle del avance"}
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}
