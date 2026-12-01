# IPA Curicó en la Roca — Proyecto de Programación Back-End

La Evaluación N4. Conserva la identidad y los recursos públicos del sitio; incorpora roles, historial, reportes CSV, Excel y PDF, y una API REST. La carpeta original no se modifica.

## Cuentas para que el profesor pruebe el sistema

Estas son las cuentas locales de evaluación. Al ejecutar `cargar_datos_demo`, las tres quedan con la contraseña que configures localmente en la variable `IPA_DEMO_PASSWORD`. Esa clave no se guarda en este repositorio.

| Rol | Usuario | Dónde iniciar sesión |
|---|---|---|
| Administrador | `admin` | `/admin/` |
| Pastor | `Pastor_IPA` | `/portal/ingresar/` |
| Líder de equipo | `Lider_IPA` | `/portal/ingresar/` |

Con el servidor iniciado en el computador, las direcciones completas son `http://127.0.0.1:8000/admin/` para Administración y `http://127.0.0.1:8000/portal/ingresar/` para Pastor y Líder. Para mostrar los tres permisos, se debe cerrar sesión entre una cuenta y otra. Son cuentas de demostración local, no para producción.

## Estructura

```text
IPA Proyecto Evaluacion N4/
├── docs/                   Guía del API y despliegue
├── iglesia_project/        Configuración Django, URLs y servidores
├── templates/admin/        Personalización del administrador
├── web/
│   ├── api/                Serializadores, permisos y endpoint REST
│   ├── fixtures/           Copia sanitizada del contenido público
│   ├── management/         Comandos para roles y datos de práctica
│   ├── migrations/         Esquema versionado de la base de datos
│   ├── static/web/         Estilos, JavaScript e imágenes del sitio
│   ├── templates/web/      Páginas públicas y espacio privado
│   ├── admin.py            Gestión CRUD, filtros y auditoría
│   ├── forms.py            Formularios y validaciones
│   ├── models.py           Entidades y relaciones
│   ├── urls.py             Rutas del sitio y del portal
│   └── views.py            Procesos, perfiles, reportes e historial
├── build.sh                Instalación, migraciones y estáticos del hosting
├── manage.py               Comandos de Django
├── Procfile                Comando de inicio en hosting compatible
└── requirements.txt        Dependencias del proyecto
```

## Ejecutar en Windows

Abre PowerShell y ejecuta, línea por línea:

```powershell
cd "C:\Users\const\OneDrive\Desktop\IPA Proyecto Evaluacion N4"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py loaddata web/fixtures/contenido_publico.json
.\.venv\Scripts\python.exe manage.py setup_roles
$env:IPA_DEMO_PASSWORD = "elige-una-clave-local"
.\.venv\Scripts\python.exe manage.py cargar_datos_demo
.\.venv\Scripts\python.exe manage.py runserver
```

Deja esa ventana abierta y visita:

- Sitio: <http://127.0.0.1:8000/>
- Administración: <http://127.0.0.1:8000/admin/>
- Espacio Pastor/equipo: <http://127.0.0.1:8000/portal/ingresar/>
- API navegable: <http://127.0.0.1:8000/api/agenda/>

El comando `cargar_datos_demo` crea los datos de práctica y configura las cuentas con la clave indicada en `IPA_DEMO_PASSWORD`. Si lo vuelvo a ejecutar, restablece esa clave para las cuentas de demostración. Usa una clave local propia y define una clave distinta y segura en el hosting. Para detener el servidor, presiona `Ctrl + C`.

Si PowerShell no encuentra `py`, instala Python y vuelve a abrir una terminal. Si no quieres activar el entorno virtual, los comandos de arriba ya usan directamente el Python de `.venv`.

## Roles y permisos

Ejecuta `python manage.py setup_roles` después de aplicar las migraciones. Los roles son:

- **Administrador:** usuario staff/superusuario; administra el contenido y las cuentas desde `/admin/`. En la barra superior puede abrir **Mi perfil** para actualizar nombre, apellido y correo, y **Cambiar contraseña** para actualizar sus credenciales. Pastor y Líder tienen las mismas opciones dentro de su portal.

- **Pastor:** revisa todos los equipos, actualiza avances, edita su perfil, guarda notas privadas, consulta historial y descarga reportes.

- **Líder de equipo:** solo ve los equipos que le asignó Administración, actualiza sus avances y administra sus propias notas.

En el administrador, crea usuarios normales y asígnales el grupo **Pastor** o **Líder de equipo**. En **Equipos de liderazgo**, relaciona al líder en “Líderes asignados”. El administrador no se asigna como un grupo: se crea con `createsuperuser`.

## Qué demuestra respecto de la evaluación

- Django, SQLite local y PostgreSQL configurable, entidades relacionadas y operaciones CRUD en el administrador.
- Tres roles, protección de rutas, notas privadas por propietario, edición de perfil y cambio de contraseña.
- Panel con cuatro indicadores de base de datos, barra de progreso y actividad reciente; avances con tres estados.
- Búsqueda, filtros, orden y paginación en la agenda API y en las listas del administrador.
- Reglas de negocio: evita duplicar un evento publicado en el mismo horario y exige explicar un avance no concretado.
- Reportes con vista previa de los datos filtrados, resumen por estado y descargas CSV, Excel y PDF que respetan los mismos filtros; historial de operaciones con fecha, actor y permisos.
- API REST de agenda con `GET` y `POST`, JSON, autenticación para crear, filtros y paginación. La guía está en [docs/API.md](docs/API.md).
- Funciones existentes que agregan valor: calendario interactivo, carga de fotos y contenido editable. La sección musical mantiene la playlist como enlace externo; no se publican letras de canciones.

## Agenda y datos de demostración

Al ejecutar `cargar_datos_demo` se cargan los seis equipos, avances para reportes y reuniones semanales. La agenda incluye oración los martes a las 19:00, reunión los miércoles a las 19:00, ensayo de A&A en la Roca los jueves a las 18:30 y reunión/Kids los domingos a las 11:00. El lugar de oración y la fecha de la salida al cerro siguen pendientes de confirmación. Los nombres de responsables se muestran como información del equipo; no se crean cuentas personales para ellos.

En el portal privado, el panel de equipos presenta los responsables y los avances. La pantalla **Reportes** usa Bootstrap 5.3 desde CDN (requiere Internet para sus estilos) en la cuadrícula, los filtros y la tabla, y permite descargar CSV, Excel y PDF.

La guía para publicar está en [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md). **La URL pública queda pendiente** hasta que la estudiante publique el proyecto desde una cuenta de hosting; la configuración local no equivale a un despliegue.


## Uso de herramientas de IA

Se utilizó un asistente de inteligencia artificial como apoyo para organizar el código, implementar funciones y preparar documentación.
