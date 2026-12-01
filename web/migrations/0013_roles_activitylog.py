import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("web", "0012_siteappearance_sitecontent_background_image_and_more"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="leadershipteam",
            name="leaders",
            field=models.ManyToManyField(
                blank=True,
                related_name="leadership_teams",
                to=settings.AUTH_USER_MODEL,
                verbose_name="Líderes asignados",
            ),
        ),
        migrations.CreateModel(
            name="ActivityLog",
            fields=[
                (
                    "id",
                    models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID"),
                ),
                ("action", models.CharField(max_length=40, verbose_name="Operación")),
                ("model_name", models.CharField(max_length=80, verbose_name="Tipo de registro")),
                ("object_id", models.CharField(blank=True, max_length=80, verbose_name="Identificador")),
                ("summary", models.CharField(max_length=240, verbose_name="Detalle")),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Fecha y hora")),
                (
                    "actor",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="activity_entries",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="Usuario",
                    ),
                ),
            ],
            options={
                "verbose_name": "Registro de actividad",
                "verbose_name_plural": "Historial de operaciones",
                "ordering": ("-created_at", "-id"),
            },
        ),
    ]
