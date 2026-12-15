# Hotel ADSO

Aplicación web para la gestión de un hotel: sitio público con carrusel de
habitaciones, autenticación de usuarios y panel administrativo para gestionar
habitaciones y la configuración del sitio.

- **Backend:** FastAPI + SQLAlchemy + SQLite (PostgreSQL opcional).
- **Frontend:** Vue 3 + Vite + Tailwind CSS 4 + SweetAlert2.

## Estructura

```
proyecto/
├── backend/          API FastAPI, base de datos e imágenes
│   ├── db/hotel.db   Base SQLite con datos de demostración
│   └── static/       Logo e imágenes de habitaciones y galería
└── frontend/         Aplicación Vue
```

## Requisitos

- Python 3.11 o superior
- Node.js 22 o superior (incluye npm)

## 1. Ejecutar el backend

```bash
cd backend
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn main:app --reload
```

Queda disponible en `http://127.0.0.1:8000`.

> No hace falta configurar nada: si no existe `backend/.env`, el proyecto usa
> automáticamente la base SQLite incluida (`backend/db/hotel.db`) con las
> habitaciones, usuarios, galería y configuración ya cargadas.
>
> Para usar PostgreSQL, copia `backend/.env.example` como `backend/.env` y
> ajusta `DATABASE_URL`.

## 2. Ejecutar el frontend

En otra terminal:

```bash
cd frontend
npm install
npm run dev
```

Abre **`http://localhost:5173`**.

> El archivo `frontend/.env` ya viene configurado con
> `VITE_BACKEND_URL=http://127.0.0.1:8000`.

## Usuarios de prueba

| Rol | Correo | Contraseña |
|---|---|---|
| Administrador | `admin@hotel.com` | `Admin123!` |
| Recepción | `recepcion@hotel.com` | `Recepcion123!` |
| Huésped | `cliente@hotel.com` | `Cliente123!` |
| Inactivo (para probar el bloqueo) | `inactivo@hotel.com` | `Inactivo123!` |

Al iniciar sesión como administrador se abre directamente
`/admin/dashboard`. El usuario con rol huésped vuelve al inicio.

## Datos incluidos

- 9 habitaciones (`101`, `102`, `201`, `202`, `203`, `204`, `205`, `301` y `302`) con precio, capacidad, amenidades y fotografías libres de derechos en `backend/static/images/rooms/`.
- Configuración del sitio: nombre, contacto, horarios, menú, redes sociales y mapa de Google embebido.

## Alcance actual

Implementado:

- Inicio público con hero genérico y listado de habitaciones disponibles.
- Catálogo público de habitaciones (`/rooms`) con búsqueda y filtro por tipo, vista de detalle (`/rooms/:id`) y galería (`/gallery`).
- Registro, inicio de sesión y recuperación de contraseña con OAuth2 / JWT.
- Panel administrativo: Dashboard, CRUD de habitaciones y configuración del sitio (incluye mapa, logo, menú y redes).
- API REST en FastAPI conectada a PostgreSQL (con SQLite como respaldo automático).

Pendiente (se muestra como "Módulo en construcción" o vista provisional):

- Administración de Galería, Usuarios y Reservas.

## Notas

- La recuperación de contraseña no envía correos: el enlace se imprime en la consola del backend.
- Las fotografías de las habitaciones y el logo son libres de derechos de autor (generadas y de Wikimedia Commons); ver `backend/static/images/rooms/SOURCES.txt`.
- El CORS del backend está configurado para `localhost` y `127.0.0.1` en los puertos 5173 y 5174.
