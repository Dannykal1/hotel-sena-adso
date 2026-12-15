# Plataforma de Reservas y Gestión — Hotel ADSO

Solución integral diseñada para la administración hotelera. Combina un portal de experiencia para huéspedes con un centro de operaciones interno para el control de inventario de habitaciones y parametrización del establecimiento.

---

### Arquitectura del Sistema

* **Capa de Datos y API:** Construida sobre **FastAPI** y **SQLAlchemy**, operando de forma autónoma mediante una base de datos **SQLite** embebida (con soporte opcional para entornos **PostgreSQL**).
* **Interfaz de Usuario:** Desarrollada con **Vue 3** bajo el empaquetador **Vite**, estilizada con **Tailwind CSS 4** y notificaciones interactivas gestionadas por **SweetAlert2**.

---

### Distribución de Directorios

proyecto/
├── backend/
│   ├── db/hotel.db        # Base de datos SQLite precargada y lista para usar
│   └── static/            # Recursos gráficos (logotipo, galería y habitaciones)
└── frontend/              # Aplicación cliente (SPA) en Vue 3

---

### Guía de Despliegue Local

#### Prerrequisitos del Entorno
* Intérprete de **Python 3.11** o superior.
* Entorno de ejecución **Node.js 22** o superior (incluye gestor `npm`).

#### 1. Inicialización del Servidor (Backend)
Desplázate al directorio del servidor y prepara un entorno aislado:

cd backend
python -m venv .venv

Activa el entorno según tu sistema operativo:
* **Linux / macOS:** `source .venv/bin/activate`
* **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`

Instala los paquetes requeridos e inicia el servicio:

pip install -r requirements.txt
uvicorn main:app --reload

> El servicio responderá en `http://127.0.0.1:8000`.

* **Configuración Zero-Config:** No requiere variables de entorno iniciales. Si el archivo `backend/.env` no está presente, el sistema utiliza automáticamente `backend/db/hotel.db` con todos los datos de demostración listos.
* **Migración a PostgreSQL (Opcional):** Si deseas conectar un motor externo, duplica `backend/.env.example` como `backend/.env` y modifica la cadena `DATABASE_URL`.

#### 2. Inicialización de la Interfaz (Frontend)
En una nueva ventana de terminal, instala las dependencias visuales y levanta el servidor de desarrollo:

cd frontend
npm install
npm run dev

> Accede desde tu navegador a `http://localhost:5173`. La conexión hacia la API ya viene predefinida en `frontend/.env` (`VITE_BACKEND_URL=http://127.0.0.1:8000`).

---

### Matriz de Accesos (Entorno de Pruebas)

El sistema incluye perfiles preconfigurados para validar los distintos niveles de permisos y redirecciones:

* **Perfil Administrador** (`admin@hotel.com` / `Admin123!`) — Acceso total. Redirige automáticamente al panel `/admin/dashboard`.
* **Perfil Recepción** (`recepcion@hotel.com` / `Recepcion123!`) — Operación de mostrador.
* **Perfil Huésped** (`cliente@hotel.com` / `Cliente123!`) — Vista de cliente final. Al autenticarse retorna a la portada principal.
* **Perfil Suspendido** (`inactivo@hotel.com` / `Inactivo123!`) — Cuenta deshabilitada diseñada para verificar el bloqueo de seguridad.

---

### Inventario Precargado en Base de Datos

* **Unidades de Alojamiento:** 9 habitaciones listas para consulta (`101`, `102`, `201`, `202`, `203`, `204`, `205`, `301` y `302`), cada una con tarifas, capacidad máxima, lista de comodidades y material fotográfico almacenado en `backend/static/images/rooms/`.
* **Identidad del Establecimiento:** Información corporativa, canales de contacto, horarios de atención, estructura de navegación, enlaces sociales y ubicación georreferenciada mediante Google Maps.

---

### Estado Funcional del Proyecto

#### Módulos Operativos
* **Portal de Inicio:** Presentación principal con banner introductorio y exhibición de habitaciones disponibles.
* **Explorador y Multimedia:** Buscador de habitaciones con filtrado por categoría en `/rooms`, vista detallada por unidad en `/rooms/:id` y exhibición fotográfica en `/gallery`.
* **Seguridad y Cuentas:** Flujo completo de registro, inicio de sesión y restablecimiento de credenciales respaldado por tokens **OAuth2 / JWT**.
* **Consola Administrativa:** Panel de indicadores (`Dashboard`), gestión completa (CRUD) del inventario de habitaciones y edición de parámetros globales del sitio (identidad visual, menús, redes y mapa).
* **Servicios Web:** API REST construida en FastAPI con soporte dual (PostgreSQL principal y respaldo automático en SQLite).

#### En Fase de Desarrollo
*(Visualizados dentro del sistema como "Módulo en construcción" o vistas preliminares)*
* Administración de Galería Fotográfica.
* Gestión de Cuentas y Roles de Usuario.
* Motor y Control de Reservas.

---

### Notas Técnicas y Licenciamiento

* **Flujo de Recuperación de Clave:** El sistema no envía correos electrónicos reales; al solicitar un cambio de contraseña, el enlace de validación se imprime directamente en la terminal donde corre el backend.
* **Derechos de Autor:** Tanto el logotipo como las fotografías de las habitaciones son recursos libres de derechos (generados mediante IA y obtenidos de Wikimedia Commons). Las atribuciones exactas pueden consultarse en `backend/static/images/rooms/SOURCES.txt`.
* **Política de Orígenes Cruzados (CORS):** Configurada para aceptar peticiones locales desde `localhost` y `127.0.0.1` en los puertos `5173` y `5174`.
