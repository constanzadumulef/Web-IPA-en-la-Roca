from .models import ActivityLog


def log_activity(actor, action, model_name, obj=None, summary=""):
    """Guarda metadatos de auditoría, sin copiar notas ni solicitudes privadas."""
    ActivityLog.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        action=action,
        model_name=model_name,
        object_id=str(getattr(obj, "pk", "")) if obj else "",
        summary=(summary or str(obj or model_name))[:240],
    )
