# Publicar el proyecto

Esta carpeta incluye configuración para un servicio compatible con Django, PostgreSQL y archivos estáticos con WhiteNoise. **La publicación todavía debe hacerse desde la cuenta de hosting de la estudiante**; al terminar se debe anotar aquí la URL pública.

## Preparación

1. Sube esta carpeta a un repositorio propio en GitHub o un proveedor equivalente. No subas `.env`, la base local ni `media/`.
2. Crea una base PostgreSQL y un servicio web para Django en el proveedor elegido.
3. Configura como comando de construcción `bash build.sh` y como comando de inicio `gunicorn iglesia_project.wsgi:application`.
4. Define las variables `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` y `DATABASE_URL`. No guardes valores secretos en Git.
5. Cuando termine el primer despliegue, abre la consola del servicio y ejecuta `python manage.py createsuperuser` y `python manage.py setup_roles`.
6. Entra al administrador, crea las cuentas Pastor y Líder de equipo, asigna cada grupo y relaciona líderes con sus equipos. Comprueba inicio de sesión, agenda, API, informes y permisos.
7. Registra la URL pública aquí: **Pendiente de publicar**.

## Archivos cargados por el administrador

Las imágenes y los PDF que se suben al sitio se guardan en `MEDIA_ROOT`. En servicios con disco temporal, esos archivos pueden perderse al reiniciar o desplegar. Antes de cargar archivos reales en producción, configura almacenamiento persistente que ofrezca el proveedor. Las imágenes incluidas en `web/static/web/images/` sí forman parte del código.
