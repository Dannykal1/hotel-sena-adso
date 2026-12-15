# Guía de diseño del frontend — Hotel ADSO

Referencia de estilo extraída del código actual (`src/layouts`, `src/views`, `src/components`).
Sirve para generar nuevas pantallas con el mismo lenguaje visual.

---

## 1. Stack y arquitectura

- **Vue 3** con `<script setup>` (Composition API) y SFC `.vue`.
- **Vite** + alias `@` → `src`.
- **Tailwind CSS v4** (CSS-first): `src/assets/main.css` solo hace
  `@import "tailwindcss";` y `@import "@fortawesome/fontawesome-free/css/all.min.css";`.
  **No hay `tailwind.config.js`**: no crear uno; usar utilidades estándar.
- **Font Awesome** para todos los iconos (`fa-solid`, `fa-brands`, `fa-regular`).
- **SweetAlert2** (`import Swal from 'sweetalert2'`) para feedback y confirmaciones.
- **Axios** centralizado en `src/api/apiClient.js` (baseURL `VITE_BACKEND_URL`, token Bearer desde `localStorage.token`).
- **Vue Router** con layouts anidados: `PublicLayout`, `AuthLayout`, `AdminLayout`.
- **Pinia** instalado, pero el estado actual vive en `ref()` locales de cada vista.
- Estilos **inline con clases Tailwind**; no hay componentes `Button`, `Card`, etc.
  El único componente compartido es `components/form/PasswordInput.vue`.
  → Al generar frontend, **repetir las clases** en cada vista; no introducir un design-system abstracto sin pedirlo.

## 2. Paleta y semántica de color

| Rol | Clases |
|---|---|
| Fondo público | `bg-slate-50` |
| Fondo admin | `bg-slate-100` |
| Superficie / tarjetas | `bg-white` |
| Bordes suaves | `border-slate-100` / `border-slate-200` |
| Texto principal | `text-slate-800` |
| Texto secundario | `text-slate-500` / `text-slate-400` |
| Primario (marca/acción) | `sky-600` (hover `sky-700`) |
| Primario suave | `bg-sky-50`, `border-sky-200`, `text-sky-700`, `bg-sky-100` |
| Barra superior / sidebar | `bg-slate-900` |
| Éxito | `emerald-100/600/700` |
| Advertencia | `amber-100/600/700` |
| Peligro | `red-50/200/500/600/700` y `rose-*` |
| Info | `sky-*` |

**Primario exacto:** `#0284c7` (sky-600). Es el `confirmButtonColor` de SweetAlert.
*(En `ConfigView` aparece `#2084c7` por error; no replicarlo.)*

## 3. Tipografía y escalas

- Título de página: `text-2xl font-bold text-slate-800`
- Subtítulo de página: `text-sm text-slate-500 mt-1`
- Título de tarjeta: `text-base font-bold text-slate-800`
- Título de modal: `text-lg font-bold text-slate-800`
- Etiquetas admin: `text-xs font-bold text-slate-700 uppercase tracking-wide mb-1`
- Etiquetas auth: `text-sm font-semibold text-slate-700`
- Cuerpo: `text-sm`; metadatos: `text-xs text-slate-400/500`
- Precio/moneda: `text-sm font-semibold`, formateado con
  `Intl.NumberFormat("es-CO", { style: "currency", currency: "COP", maximumFractionDigits: 0 })`.

## 4. Radios, sombras y espaciado

- Inputs y botones: `rounded-lg`
- CTA grandes y tarjetas: `rounded-xl` / `rounded-2xl`
- Badges/pills: `rounded-full`
- Tarjetas: `rounded-2xl border border-slate-100 bg-white shadow-sm`
- Modal: `rounded-2xl shadow-2xl border border-slate-100`
- Espaciado de página: `p-4 sm:p-6`
- Separación de bloques: `mb-6`, `space-y-4/6`, `gap-3/4/6`
- Contenedor público: `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8`

## 5. Layouts

### Público (`PublicLayout.vue`)
- Navbar `sticky top-0 z-50 bg-slate-900 text-white shadow-md`, alto `h-16`.
- Logo + nombre del hotel; enlaces `text-sm font-medium text-slate-300 hover:text-white`.
- Enlace activo: `!text-white font-semibold border-b-2 border-sky-400`.
- Botón "Ingresar": outline `border-slate-500 rounded-lg hover:bg-sky-600`.
- Menú móvil con `md:hidden` y toggle `fa-bars` / `fa-xmark`.
- Footer `bg-slate-900 text-slate-300 pt-12 pb-6 mt-12`, grid de 12 columnas.

### Auth (`AuthLayout.vue`)
- Fondo degradado: `bg-linear-to-br from-slate-100 via-slate-50 to-sky-100`.
- Decoración: `bg-[radial-gradient(circle_at_20%_30%,rgba(14,165,233,0.12),transparent_45%)]`.
- Contenedor `max-w-md`; tarjeta `bg-white rounded-2xl shadow-xl border border-slate-100 p-6 sm:p-8`.
- Logo centrado `h-20`/`h-24 w-auto object-contain`.
- Enlace "Volver al inicio" arriba a la izquierda.

### Admin (`AdminLayout.vue`)
- Contenedor `min-h-screen flex bg-slate-100`.
- Sidebar `bg-slate-900 text-slate-200`, colapsable `w-60` / `w-18`.
- Item activo: `bg-sky-600 text-white shadow-sm`; inactivo `text-slate-300 hover:bg-slate-800`.
- Header blanco `h-16 border-b border-slate-200 px-4`, botón hamburguesa y menú de usuario.
- Contenido: `<main>` con vista que aporta `p-4 sm:p-6`.

## 6. Patrones de componentes

### Encabezado de página
```html
<div class="mb-6">
  <h2 class="text-2xl font-bold text-slate-800">Título</h2>
  <p class="text-sm text-slate-500 mt-1">Descripción breve.</p>
</div>
```
Con acción a la derecha: `flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4`.

### Botones
- **Primario:** `inline-flex items-center justify-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-offset-2 disabled:opacity-60 transition-colors`
- **Secundario:** `rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-50 disabled:opacity-60 transition-colors`
- **Suave (sky):** `inline-flex items-center gap-1.5 rounded-lg border border-sky-200 bg-sky-50 px-3 py-1.5 text-xs font-semibold text-sky-700 hover:bg-sky-600 hover:text-white disabled:opacity-60 transition-colors`
- **Neutro suave:** `rounded-lg bg-slate-100 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-sky-600 hover:text-white transition-colors`
- **Peligro:** `rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs font-semibold text-red-600 hover:bg-red-600 hover:text-white transition-colors`
- **Icono de tabla:** `rounded-lg p-2 text-sky-600 hover:bg-sky-50` / `text-rose-600 hover:bg-rose-50`
- CTA de guardado destacado: `rounded-xl px-6 py-3 shadow-md`.
- Siempre: `transition-colors`, estado `disabled:opacity-60`, icono FA + texto, y spinner
  `<i class="fa-solid fa-circle-notch fa-spin"></i>` cuando carga.

### Formularios
```html
<div>
  <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
    Campo *
  </label>
  <input
    class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800
           placeholder:text-slate-400 focus:border-sky-500 focus:outline-none
           focus:ring-2 focus:ring-sky-200 disabled:bg-slate-100"
  />
</div>
```
- Error: `border-red-500 focus:ring-red-200` + mensaje
  `<p class="mt-1.5 text-xs text-red-600 flex items-center gap-1"><i class="fa-solid fa-circle-exclamation"></i>...</p>`.
- Rejillas: `grid grid-cols-1 sm:grid-cols-2 gap-4` (formularios) / `sm:grid-cols-3` (campos cortos).
- Contraseña: usar `PasswordInput.vue` (v-model, `error`, `disable`, ojo para mostrar/ocultar).
- Carga de archivos: input `class="hidden"` + botón que dispara `.click()` + preview.
- Chips (amenidades): `inline-flex items-center gap-1.5 rounded-full bg-sky-50 border border-sky-200 px-3 py-1 text-xs font-medium text-sky-700` dentro de `flex flex-wrap gap-2`.

### Tarjetas
- Básica: `rounded-2xl bg-white border border-slate-100 p-6 shadow-sm`.
- Módulo del dashboard: `group cursor-pointer rounded-2xl bg-white border border-slate-100 p-6 shadow-sm transition-all duration-200 hover:-translate-y-1.5 hover:shadow-xl hover:border-sky-200`, icono en `flex h-16 w-16 items-center justify-center rounded-2xl text-3xl` con fondo de acento.

### Tabla
```html
<div class="overflow-hidden rounded-2xl bg-white border border-slate-100 shadow-sm">
  <div class="overflow-x-auto">
    <table class="w-full text-left border-collapse">
      <thead>
        <tr><th class="py-3.5 px-4">Columna</th></tr>
      </thead>
      <tbody class="divide-y divide-slate-100 text-sm">
        <tr class="hover:bg-slate-50/80 transition-colors">...</tr>
      </tbody>
    </table>
  </div>
</div>
```
- Miniatura: `h-16 w-16 rounded-lg bg-slate-100 border border-slate-200 overflow-hidden`.
- Badge de estado: `inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize` + colores por estado.

### Estados de estado (badges)
- Disponible: `bg-emerald-100 text-emerald-700 border-emerald-200`
- Ocupada: `bg-amber-100 text-amber-700 border-amber-200`
- Mantenimiento: `bg-rose-100 text-rose-700 border-rose-200`
- Neutro: `bg-slate-100 text-slate-700 border-slate-200`

### Modal
```html
<div class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-sm p-4 overflow-y-auto">
  <div class="w-full max-w-2xl rounded-2xl bg-white shadow-2xl border border-slate-100 overflow-hidden my-8">
    <div class="flex items-center justify-between border-b border-slate-100 px-6 py-4 bg-slate-50">
      <h3 class="text-lg font-bold text-slate-800">Título</h3>
      <button class="rounded-lg p-1.5 text-slate-400 hover:bg-slate-200 hover:text-slate-700">
        <i class="fa-solid fa-xmark text-lg"></i>
      </button>
    </div>
    <form class="p-6 space-y-4 max-h-[80vh] overflow-y-auto">
      ...
      <div class="flex items-center justify-end gap-2 border-t border-slate-100 pt-4">
        <button type="button" class="...secundario">Cancelar</button>
        <button type="submit" class="...primario">Guardar</button>
      </div>
    </form>
  </div>
</div>
```

### Carga y estados vacíos
- Loader de página: contenedor `flex flex-col items-center justify-center py-20 text-slate-500` + `fa-circle-notch fa-spin text-3xl text-sky-600 mb-3` + `text-sm font-medium`.
- Vacío: `rounded-2xl bg-white border border-slate-100 p-12 text-center shadow-sm`, icono en círculo `h-14 w-14 rounded-full bg-slate-100 text-slate-400 text-2xl`, `h3` + `p`.
- Módulo no implementado: misma tarjeta con icono de color e "Módulo en construcción".

### Alertas (SweetAlert2)
```js
Swal.fire({
  icon: "success" | "error" | "warning",
  title: "...",
  text: "...",
  confirmButtonColor: "#0284c7",
});
```
- Éxito breve en subidas: `timer: 1800, showConfirmButton: false`.
- Confirmar borrado: `showCancelButton: true, confirmButtonColor: "#dc2626", cancelButtonColor: "#64748b"`.
- Alerta inline (auth): `bg-red-50 border border-red-200 text-red-700` con `fa-triangle-exclamation` y botón de cierre.

## 7. Convenciones de código Vue

- Variables y funciones en inglés/camelCase (`isLoading`, `isSaving`, `isUploading`, `loadRooms`, `handleSubmit`); textos de UI en español.
- Patrón de formulario: factory `const defaultForm = () => ({...})` + `const form = ref(defaultForm())`.
- Modales: `isModalOpen`, `isEditing`, `currentRoomId`; al editar, **clonar arrays** (`[...room.amenities]`).
- Carga de datos en `onMounted`; filtros con `computed` en cliente.
- Cada llamada API en `try / catch / finally`, apagando el flag en `finally` y mostrando SweetAlert en `catch`.
- Servicios en `src/services/*.js`: funciones `async` exportadas con nombre, `await apiClient...` y `return response.data`.
- Formularios con `@submit.prevent="handler"`; nunca recargar página.
- Comentarios de sección en español: `<!--Encabezado-->`, `<!--Tabla-->`, `<!--Modal-->`.
- Imágenes subidas: guardar la URL (`/static/images/...`) y resolverla con helper que antepone `VITE_BACKEND_URL`.

## 8. Responsive

- Mobile-first: `flex flex-col sm:flex-row`, `grid-cols-1 md:grid-cols-3`.
- Ocultar/mostrar navegación: `hidden md:flex` / `md:hidden`.
- Anchos máximos: `max-w-md` (auth), `max-w-2xl` (modal), `max-w-7xl` (público).
- Sidebar admin colapsable; tablas siempre dentro de `overflow-x-auto`.

## 9. Contenido

- Todo el copy en **español**, tono directo y profesional.
- Títulos en sentence case ("Gestión de habitaciones", "Configuración del Sitio").
- Metadatos en singular/plural correcto y moneda COP.
- Iconos coherentes: `fa-hotel`, `fa-door-open`, `fa-images`, `fa-calendar-check`,
  `fa-users`, `fa-gear`, `fa-gauge-high`, `fa-pen-to-square`, `fa-trash-can`.

---

## 10. Errores presentes en el código actual que NO se deben replicar

- Clases rotas: `text-withe`, `texxt-center`, `trasition-colors`, `focus:ting-2`,
  `divide y divide-slate-100`, `fa-solid-`, `aspect-videp`, `border-lg`,
  `background-blur-xs`, `max-xs`.
- `accentBg` del Dashboard con espacios dentro de las clases (`"group-hover: bg-sky-600"`).
- `icon: "succes"` en ConfigView (SweetAlert no muestra icono).
- `confirmButtonColor: "#2084c7"` (debe ser `#0284c7`).
- `isLoading.vale` en RegisterView.
- Falta de `await` en servicios (ya corregido en `createRoom`).
- Etiquetas duplicadas tipo `border-b` en el mismo contenedor.
- `flex-wrap` sin `flex`.
- Vistas públicas y módulos Galería/Usuarios/Reservas aún son stubs.

## 11. Checklist para una nueva vista

1. `<script setup>` con imports, refs de estado y `onMounted`.
2. Contenedor raíz `div.p-4.sm:p-6` (admin) o composición dentro del layout (público/auth).
3. Encabezado con `h2` + `p`.
4. Loader / vacío / contenido con `v-if` / `v-else-if` / `v-else`.
5. Tarjetas `rounded-2xl bg-white border border-slate-100 shadow-sm`.
6. Formularios con el bloque label + input + error.
7. Acciones primarias en `sky-600`; destructivas en `red/rose`.
8. SweetAlert con `#0284c7` y textos en español.
9. Estados `isLoading` / `isSaving` deshabilitando controles y mostrando spinner.
10. Revisar responsive (`sm`, `md`, `lg`) y `overflow-x-auto` en tablas.
