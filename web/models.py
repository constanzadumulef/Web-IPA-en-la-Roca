from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, RegexValidator
from django.conf import settings
from django.db import models
from django.utils import timezone


IMAGE_VALIDATOR = [FileExtensionValidator(["jpg", "jpeg", "png", "webp"])]
COLOR_VALIDATOR = RegexValidator(r"^#[0-9A-Fa-f]{6}$", "Usa un color hexadecimal, por ejemplo #A88A68.")


class SiteContent(models.Model):
    """Textos, enlaces e imágenes editables desde el panel de administración."""

    color_primary = models.CharField("Color principal", max_length=7, default="#AA7444", validators=[COLOR_VALIDATOR], help_text="Color de acento y detalles.")
    color_dark = models.CharField("Color oscuro", max_length=7, default="#090909", validators=[COLOR_VALIDATOR], help_text="Botones y fondos oscuros.")
    color_background = models.CharField("Color de fondo", max_length=7, default="#F8F6F2", validators=[COLOR_VALIDATOR], help_text="Fondo base de la página.")
    color_text = models.CharField("Color del texto", max_length=7, default="#211B17", validators=[COLOR_VALIDATOR], help_text="Texto principal.")
    color_header = models.CharField("Fondo del menú", max_length=7, default="#F9F6F1", validators=[COLOR_VALIDATOR])
    color_hero = models.CharField("Fondo de la portada", max_length=7, default="#C3B6AA", validators=[COLOR_VALIDATOR])
    color_sections = models.CharField("Fondo de secciones destacadas", max_length=7, default="#B3A69A", validators=[COLOR_VALIDATOR])
    color_cards = models.CharField("Fondo de tarjetas", max_length=7, default="#FFFFFF", validators=[COLOR_VALIDATOR])
    background_image = models.FileField(
        "Imagen de fondo del sitio", upload_to="fondos/", blank=True,
        validators=IMAGE_VALIDATOR,
        help_text="Opcional. JPG, PNG o WebP. Si lo dejas vacío se usa solo el color de fondo.",
    )

    brand_name = models.CharField("Nombre corto de la iglesia", max_length=80, default="IPA")
    brand_tagline = models.CharField("Frase bajo el nombre", max_length=120, default="CURICÓ · EN LA ROCA")
    nav_home = models.CharField("Navegación: inicio", max_length=40, default="Inicio")
    nav_church = models.CharField("Navegación: iglesia", max_length=40, default="La iglesia")
    nav_kids = models.CharField("Navegación: Kids", max_length=40, default="Kids")
    nav_agenda = models.CharField("Navegación: agenda", max_length=40, default="Agenda")
    nav_contact = models.CharField("Navegación: contacto", max_length=40, default="Contacto")
    nav_prayer = models.CharField("Navegación: pedir oración", max_length=40, default="Pedir oración")
    login_button = models.CharField("Botón de ingreso", max_length=50, default="Ingresar")
    welcome_enabled = models.BooleanField("Mostrar ventana de bienvenida", default=True)
    welcome_title = models.CharField("Título de bienvenida emergente", max_length=120, default="Bienvenida a IPA en la Roca")
    welcome_greeting = models.CharField("Saludo de bienvenida", max_length=120, default="Que el Señor te bendiga.")
    welcome_message = models.TextField(
        "Mensaje de bienvenida",
        default="Queremos darte la bienvenida a nuestra iglesia. Como hermanos, estamos felices de que busques primeramente a Dios.",
    )
    welcome_address = models.CharField("Dirección para visitar", max_length=180, default="Estado 131, Curicó")
    welcome_schedule = models.TextField(
        "Horarios de reunión",
        default="Miércoles · 19:30\nDomingos · 11:00",
    )
    welcome_verse = models.TextField(
        "Cita bíblica de bienvenida",
        default="Jehová te bendiga, y te guarde; Jehová haga resplandecer su rostro sobre ti, y tenga de ti misericordia; Jehová alce sobre ti su rostro, y ponga en ti paz.",
    )
    welcome_verse_reference = models.CharField("Referencia de la cita", max_length=80, default="Números 6:24–26")
    footer_brand = models.CharField("Nombre del pie de página", max_length=120, default="IPA Curicó · en la Roca")
    footer_text = models.CharField("Frase del pie de página", max_length=200, default="Una comunidad para crecer juntos en la fe.")
    footer_copyright = models.CharField("Texto de derechos", max_length=120, default="© 2026 IPA Curicó")

    hero_eyebrow = models.CharField("Etiqueta principal", max_length=100, default="IPA Curicó · en la Roca")
    hero_title = models.CharField("Título de bienvenida", max_length=220, default="Un lugar para creer, crecer y compartir.")
    hero_description = models.TextField("Presentación de bienvenida", default="Somos una familia de fe con las puertas abiertas. Nos encantaría conocerte y caminar contigo.")
    hero_button = models.CharField("Texto del botón de bienvenida", max_length=90, default="Conoce nuestra iglesia")
    hero_note = models.CharField("Frase breve de bienvenida", max_length=150, default="Todos son bienvenidos.")
    hero_photo_caption = models.CharField("Texto sobre la foto principal", max_length=140, default="IPA Curicó · una familia de fe")
    hero_image = models.FileField("Foto principal", upload_to="portada/", blank=True, validators=IMAGE_VALIDATOR)

    verse_reference = models.CharField("Referencia bíblica", max_length=80, default="Mateo 19:26")
    verse_prefix = models.CharField("Palabras antes de la frase", max_length=80, default="Todo es")
    verse_word = models.CharField("Palabra destacada", max_length=80, default="Posible")
    verse_script = models.CharField("Frase manuscrita", max_length=100, default="para Dios")
    verse_quote = models.CharField("Cita completa", max_length=220, default="Para Dios todo es posible.")

    live_title = models.CharField("Título de transmisión", max_length=140, default="Nos encontramos en vivo")
    live_description = models.TextField("Descripción de transmisión", default="Acompáñanos en nuestro próximo encuentro.")
    live_url = models.URLField("Enlace para ver la transmisión", blank=True)
    live_embed_url = models.URLField(
        "Enlace del reproductor integrado",
        blank=True,
        help_text="Enlace de inserción de YouTube u otra plataforma compatible.",
    )
    live_card_button = models.CharField("Botón de transmisión", max_length=100, default="Ver transmisión en vivo")
    live_pending_text = models.CharField("Aviso sin enlace de transmisión", max_length=160, default="El enlace se publicará aquí próximamente")

    intro_eyebrow = models.CharField("Etiqueta de presentación", max_length=100, default="Una iglesia, una familia")
    intro_title = models.CharField("Título de presentación", max_length=220, default="La fe se vive mejor en comunidad.")
    intro_description = models.TextField("Texto de presentación", default="En IPA Curicó queremos que encuentres un espacio para acercarte a Dios, compartir con otros y crecer en cada etapa de tu vida.")
    intro_link_text = models.CharField("Enlace a nuestra historia", max_length=100, default="Conoce nuestra historia")
    intro_image = models.FileField("Foto de reunión", upload_to="portada/", blank=True, validators=IMAGE_VALIDATOR)
    intro_photo_caption = models.CharField("Texto sobre la foto de reunión", max_length=160, default="En la casa del Señor, todos son bienvenidos.")

    moments_eyebrow = models.CharField("Etiqueta de comunidad", max_length=100, default="Nuestra vida en comunidad")
    moments_title = models.CharField("Título de comunidad", max_length=180, default="Fe que compartimos")
    moments_description = models.TextField("Texto de comunidad", default="Celebramos juntos, aprendemos juntos y estamos presentes en cada etapa.")

    kids_eyebrow = models.CharField("Etiqueta de Kids", max_length=100, default="IPA Kids")
    kids_title = models.CharField("Título de Kids", max_length=180, default="Un espacio para crecer con alegría.")
    kids_description = models.TextField("Texto de Kids", default="Un lugar pensado para que niños y niñas aprendan de Jesús, formen amistades y vivan experiencias seguras y llenas de alegría.")
    kids_button = models.CharField("Texto del botón de Kids", max_length=100, default="Conoce IPA Kids")
    kids_image = models.FileField("Foto de actividades Kids", upload_to="kids/", blank=True, validators=IMAGE_VALIDATOR)

    worship_eyebrow = models.CharField("Etiqueta de alabanza", max_length=100, default="Alabanza")
    worship_title = models.CharField("Título de alabanza", max_length=180, default="Cantamos juntos")
    worship_description = models.TextField("Texto de alabanza", default="Escucha las canciones que compartimos en nuestros encuentros.")
    playlist_url = models.URLField("Enlace a la playlist", blank=True)
    playlist_title = models.CharField("Título de la playlist", max_length=100, default="Nuestra playlist")
    playlist_description = models.CharField("Descripción de la playlist", max_length=180, default="Escucha las canciones que compartimos.")
    instagram_url = models.URLField("Enlace a Instagram", blank=True)
    instagram_title = models.CharField("Título de Instagram", max_length=100, default="Síguenos en Instagram")
    instagram_description = models.CharField("Descripción de Instagram", max_length=180, default="Conoce lo que vivimos durante la semana.")
    bible_rvr_download_url = models.URLField(
        "Enlace para leer o descargar la RVR1960",
        default="https://www.bible.com/es/versions/149",
    )
    bible_women_download_url = models.URLField(
        "Enlace para descargar la Biblia para mujeres",
        default="https://play.google.com/store/apps/details?id=biblia.para.mujeres.diaria",
        help_text="Enlace a Google Play. Puedes cambiarlo por otro recurso legítimo.",
    )
    daily_word_enabled = models.BooleanField("Mostrar ventana de la palabra de hoy", default=True)
    daily_word_date = models.DateField("Fecha de la palabra", default=timezone.localdate)
    daily_word_reference = models.CharField("Cita de la palabra de hoy", max_length=100, default="Josué 1:9 · RVR1960")
    daily_word_text = models.TextField(
        "Texto de la palabra de hoy",
        default="Mira que te mando que te esfuerces y seas valiente; no temas ni desmayes, porque Jehová tu Dios estará contigo en dondequiera que vayas.",
    )
    daily_word_online_url = models.URLField(
        "Enlace para leer la palabra de hoy",
        default="https://www.bible.com/bible/149/jos.1.9.rvr1960",
    )
    live_card_title = models.CharField("Título de la tarjeta en vivo", max_length=100, default="Transmisiones en vivo")
    live_card_description = models.CharField("Descripción de la tarjeta en vivo", max_length=180, default="Acompáñanos desde cualquier lugar.")

    events_eyebrow = models.CharField("Etiqueta de agenda", max_length=100, default="Mantente al día")
    events_title = models.CharField("Título de agenda", max_length=180, default="Lo que viene")
    events_description = models.TextField("Texto de agenda", default="Fechas y actividades para compartir como iglesia.")

    giving_eyebrow = models.CharField("Etiqueta de ofrendas", max_length=100, default="Generosidad")
    giving_title = models.CharField("Título de ofrendas", max_length=220, default="Gracias por ser parte de lo que Dios hace.")
    giving_description = models.TextField("Texto de ofrendas", default="Pronto encontrarás aquí los datos oficiales para realizar una ofrenda.")
    bank_details = models.TextField("Datos para ofrendar", blank=True, help_text="Se mostrarán públicamente en la página.")
    giving_button = models.CharField("Botón de ofrendas", max_length=80, default="Consultar")

    prayer_eyebrow = models.CharField("Etiqueta de oración", max_length=100, default="Estamos contigo")
    prayer_title = models.CharField("Título de oración", max_length=180, default="¿Podemos orar por ti?")
    prayer_description = models.TextField("Texto de oración", default="Queremos acompañarte. Escríbenos para compartir una solicitud de oración.")
    prayer_url = models.URLField("Enlace al formulario de oración", blank=True)
    prayer_button = models.CharField("Botón de oración", max_length=100, default="Enviar solicitud de oración")

    portal_title = models.CharField("Título del equipo", max_length=180, default="Espacio para nuestro equipo")
    portal_description = models.TextField("Descripción del equipo", default="Ingresa para revisar los avances de liderazgo y tus notas privadas.")

    about_hero_title = models.CharField("Título de nuestra historia", max_length=180, default="Nuestra historia")
    about_hero_description = models.TextField("Presentación de nuestra historia", default="Una comunidad de fe, esperanza y familia.")
    about_intro_eyebrow = models.CharField("Etiqueta de quiénes somos", max_length=100, default="Quiénes somos")
    about_intro_title = models.CharField("Título de quiénes somos", max_length=180, default="Una familia que camina unida.")
    about_intro_text = models.TextField("Texto de quiénes somos", default="Somos una comunidad de fe unida por el amor de Cristo.")
    about_mission_title = models.CharField("Título de misión", max_length=80, default="Misión")
    about_mission_text = models.TextField("Misión", default="Llevar el mensaje de Cristo a cada rincón de nuestra comunidad.")
    about_vision_title = models.CharField("Título de visión", max_length=80, default="Visión")
    about_vision_text = models.TextField("Visión", default="Ser una iglesia que transforma vidas y comunidades.")
    about_values_title = models.CharField("Título de valores", max_length=80, default="Valores")
    about_values = models.TextField("Valores (uno por línea)", default="Fe\nFamilia\nServicio\nComunidad")
    timeline_title = models.CharField("Título de trayectoria", max_length=140, default="Nuestra trayectoria")
    timeline_empty_text = models.CharField("Aviso sin hitos de trayectoria", max_length=200, default="Comparte con nosotros los momentos que forman la historia de IPA Curicó.")

    class Meta:
        verbose_name = "Contenido del sitio"
        verbose_name_plural = "Contenido del sitio"

    def __str__(self):
        return "Contenido de IPA Curicó"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        return None


class SiteAppearance(SiteContent):
    """Entrada directa al panel para cambiar la apariencia del sitio."""

    class Meta:
        proxy = True
        verbose_name = "Apariencia del sitio"
        verbose_name_plural = "Apariencia del sitio"


class CommunityMoment(models.Model):
    title = models.CharField("Título", max_length=140)
    label = models.CharField("Etiqueta breve", max_length=100, blank=True)
    description = models.TextField("Descripción")
    image = models.FileField(
        "Foto",
        upload_to="momentos/",
        blank=True,
        validators=IMAGE_VALIDATOR,
        help_text="Sube una foto JPG, PNG o WebP. Si la dejas vacía se usará la imagen de respaldo.",
    )
    fallback_image = models.CharField(
        "Imagen de respaldo",
        max_length=120,
        default="bautismos.png",
        help_text="Nombre de un archivo de web/static/web/images.",
    )
    order = models.PositiveSmallIntegerField("Orden", default=0)
    is_active = models.BooleanField("Visible en la página", default=True)

    class Meta:
        ordering = ("order", "id")
        verbose_name = "Momento de comunidad"
        verbose_name_plural = "Momentos de comunidad"

    def __str__(self):
        return self.title


class WorshipSongLyrics(models.Model):
    title = models.CharField("Nombre de la canción", max_length=160)
    lyrics_file = models.FileField(
        "Archivo de letras (PDF)",
        upload_to="letras/",
        validators=[FileExtensionValidator(["pdf"])],
        help_text="Sube las letras en PDF para que las personas puedan descargarlas.",
    )
    order = models.PositiveSmallIntegerField("Orden", default=0)
    is_active = models.BooleanField("Visible en la página", default=True)

    class Meta:
        ordering = ("order", "title")
        verbose_name = "Letra de canción"
        verbose_name_plural = "Letras de canciones"

    def __str__(self):
        return self.title


class ChurchEvent(models.Model):
    title = models.CharField("Nombre del evento", max_length=160)
    date = models.DateTimeField("Fecha y hora")
    repeat_weekly = models.BooleanField("Repetir cada semana", default=False)
    description = models.TextField("Descripción", blank=True)
    location = models.CharField("Lugar", max_length=160, blank=True)
    link = models.URLField("Enlace de información o inscripción", blank=True)
    is_published = models.BooleanField("Publicado", default=True)

    class Meta:
        ordering = ("date",)
        verbose_name = "Evento"
        verbose_name_plural = "Agenda de eventos"

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.is_published and self.title and self.date:
            duplicate = ChurchEvent.objects.filter(
                title__iexact=self.title.strip(), date=self.date, is_published=True
            ).exclude(pk=self.pk)
            if duplicate.exists():
                raise ValidationError({"title": "Ya existe un evento publicado con el mismo nombre y horario."})


class ChurchMilestone(models.Model):
    year = models.CharField("Año o fecha", max_length=30)
    title = models.CharField("Título", max_length=140)
    description = models.TextField("Descripción", blank=True)
    order = models.PositiveSmallIntegerField("Orden", default=0)
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ("order", "id")
        verbose_name = "Hito de la historia"
        verbose_name_plural = "Trayectoria de la iglesia"

    def __str__(self):
        return f"{self.year} · {self.title}"


class LeadershipTeam(models.Model):
    name = models.CharField("Nombre del equipo", max_length=120)
    responsible_names = models.CharField("Responsables (nombres)", max_length=240, blank=True, help_text="Nombres informativos; no crean cuentas de acceso.")
    description = models.TextField("Descripción", blank=True)
    order = models.PositiveSmallIntegerField("Orden", default=0)
    is_active = models.BooleanField("Visible para el usuario", default=True)
    leaders = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        verbose_name="Líderes asignados",
        related_name="leadership_teams",
        blank=True,
    )

    class Meta:
        ordering = ("order", "name")
        verbose_name = "Equipo de liderazgo"
        verbose_name_plural = "Equipos de liderazgo"

    def __str__(self):
        return self.name


class TeamProgress(models.Model):
    class Status(models.TextChoices):
        ACHIEVED = "achieved", "Logrado"
        IN_PROGRESS = "in_progress", "En proceso"
        NOT_COMPLETED = "not_completed", "No concretado"

    team = models.ForeignKey(
        LeadershipTeam,
        verbose_name="Equipo",
        related_name="progress_items",
        on_delete=models.CASCADE,
    )
    title = models.CharField("Avance o meta", max_length=160)
    description = models.TextField("Detalle", blank=True)
    status = models.CharField(
        "Estado", max_length=20, choices=Status.choices, default=Status.IN_PROGRESS
    )
    target_date = models.DateField("Fecha objetivo", blank=True, null=True)
    order = models.PositiveSmallIntegerField("Orden", default=0)
    updated_at = models.DateTimeField("Última actualización", auto_now=True)

    class Meta:
        ordering = ("team__order", "order", "id")
        verbose_name = "Avance de equipo"
        verbose_name_plural = "Avances de equipos"

    def __str__(self):
        return f"{self.team}: {self.title}"

    def clean(self):
        super().clean()
        if self.status == self.Status.NOT_COMPLETED and not self.description.strip():
            raise ValidationError({"description": "Cuéntanos brevemente por qué no se concretó este avance."})


class PersonalNote(models.Model):
    """Private notes: only their owner can access them through the portal."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Usuario",
        related_name="private_notes",
        on_delete=models.CASCADE,
    )
    title = models.CharField("Título", max_length=120)
    body = models.TextField("Nota")
    created_at = models.DateTimeField("Creada", auto_now_add=True)
    updated_at = models.DateTimeField("Actualizada", auto_now=True)

    class Meta:
        ordering = ("-updated_at", "-id")
        verbose_name = "Nota privada"
        verbose_name_plural = "Notas privadas"

    def __str__(self):
        return self.title


class PrayerRequest(models.Model):
    """Prayer messages submitted by visitors; available only in the admin."""

    name = models.CharField("Nombre (opcional)", max_length=120, blank=True)
    contact = models.CharField("WhatsApp (opcional)", max_length=180, blank=True)
    message = models.TextField("Solicitud de oración")
    created_at = models.DateTimeField("Recibida", auto_now_add=True)

    class Meta:
        ordering = ("-created_at", "-id")
        verbose_name = "Solicitud de oración"
        verbose_name_plural = "Solicitudes de oración"

    def __str__(self):
        return f"Solicitud de {self.name or 'visita'} · {self.created_at:%d/%m/%Y}"


class MemberRegistration(models.Model):
    """Private requests from visitors who want to begin the membership process."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        CONTACTED = "contacted", "Contactada"
        IN_PROGRESS = "in_progress", "En conversación"
        COMPLETED = "completed", "Proceso completado"

    full_name = models.CharField("Nombre y apellido", max_length=150)
    email = models.EmailField("Correo electrónico", blank=True)
    phone = models.CharField("Teléfono o WhatsApp", max_length=40, blank=True)
    message = models.TextField("Mensaje (opcional)", blank=True, max_length=1200)
    privacy_consent = models.BooleanField("Aceptó el aviso de privacidad", default=False)
    status = models.CharField("Estado", max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField("Fecha de solicitud", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ("-created_at", "-id")
        verbose_name = "Solicitud de membresía"
        verbose_name_plural = "Solicitudes de membresía"

    def clean(self):
        from django.core.exceptions import ValidationError

        if not self.email and not self.phone:
            raise ValidationError("Indica un correo o un teléfono para poder contactarte.")
        if not self.privacy_consent:
            raise ValidationError({"privacy_consent": "Se necesita autorización para usar estos datos con el fin de responder esta solicitud."})

    def __str__(self):
        return f"Solicitud de membresía · {self.created_at:%d/%m/%Y}"


class ActivityLog(models.Model):
    """Bitácora sin contenido privado de notas ni de solicitudes de oración."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Usuario",
        related_name="activity_entries",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    action = models.CharField("Operación", max_length=40)
    model_name = models.CharField("Tipo de registro", max_length=80)
    object_id = models.CharField("Identificador", max_length=80, blank=True)
    summary = models.CharField("Detalle", max_length=240)
    created_at = models.DateTimeField("Fecha y hora", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ("-created_at", "-id")
        verbose_name = "Registro de actividad"
        verbose_name_plural = "Historial de operaciones"

    def __str__(self):
        return f"{self.action} · {self.model_name} · {self.created_at:%d/%m/%Y %H:%M}"


