# API de agenda

La API usa la misma base de datos que la agenda del sitio. Devuelve JSON y ofrece la interfaz navegable de Django REST Framework.

## Consultar eventos

`GET /api/agenda/` devuelve los próximos eventos publicados. La respuesta está paginada.

Parámetros opcionales:

- `buscar`: busca texto en el título, la descripción y el lugar.
- `desde` y `hasta`: filtran fechas en formato `AAAA-MM-DD`.
- `orden`: `fecha`, `-fecha`, `titulo` o `-titulo`.
- `page`: número de página.

Ejemplo para PowerShell:

```powershell
curl.exe "http://127.0.0.1:8000/api/agenda/?buscar=bienvenida&desde=2026-01-01&orden=fecha"
```

## Crear un evento

Puede crear eventos una cuenta staff/superusuario o una cuenta del grupo **Pastor**. Una cuenta líder y las visitas pueden consultar, pero no crear.

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/agenda/" `
  -u "Pastor_IPA:TU_CONTRASEÑA_LOCAL" `
  -H "Content-Type: application/json" `
  -d '{"title":"Encuentro de jóvenes","date":"2026-12-05T19:30:00-03:00","description":"Reunión de la comunidad","location":"Estado 131, Curicó","link":"","is_published":true}'
```

También se puede abrir `/api/agenda/` en el navegador, iniciar sesión como Pastor o Administrador y usar el formulario de la interfaz navegable.

La API implementa `GET` y `POST`, validación de fechas y eventos duplicados, búsqueda, filtros, orden y paginación. Los eventos creados aparecen en la agenda web.
