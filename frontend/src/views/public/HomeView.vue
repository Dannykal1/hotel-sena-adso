<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue';
import { fetchRooms } from '../../services/roomService';

const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000';

const AUTOPLAY_MS = 6000;
const prefersReducedMotion =
    typeof window !== 'undefined' &&
    window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

const rooms = ref([]);
const isLoading = ref(true);
const hasError = ref(false);
const activeIndex = ref(0);
const isPaused = ref(false);
const imageErrors = ref({});

let timer = null;
let touchStartX = 0;

const typeLabels = {
    estandar: 'Estándar',
    doble: 'Doble',
    suite: 'Suite',
    familiar: 'Familiar',
    cabaña: 'Cabaña',
    'suite presidencial': 'Suite Presidencial',
};

const formatType = (type) => {
    const key = String(type || '').trim().toLowerCase();
    return typeLabels[key] || type || 'Habitación';
};

const capacityLabel = (capacity) => {
    const value = Number(capacity) || 0;
    return `${value} ${value === 1 ? 'persona' : 'personas'}`;
};

const formatCurrency = (value) => {
    return new Intl.NumberFormat('es-CO', {
        style: 'currency',
        currency: 'COP',
        maximumFractionDigits: 0,
    }).format(Number(value || 0));
};

const getImageUrl = (path) => {
    if (!path) return '';
    if (path.startsWith('http')) return path;
    const base = backendUrl.replace(/\/+$/, '');
    return `${base}${path.startsWith('/') ? path : `/${path}`}`;
};

// Descuentos de temporada por número de habitación (editable).
// Para quitar uno, borra su línea; para agregar otro, usa el número como clave.
const seasonalOffers = {
    '102': { discount: 15, label: 'Temporada baja' },
    '301': { discount: 20, label: 'Temporada baja' },
};

const getOffer = (room) => seasonalOffers[String(room.room_number)] || null;

const finalPrice = (room) => {
    const price = Number(room.price_per_night) || 0;
    const offer = getOffer(room);
    if (!offer) return price;
    return Math.round((price * (1 - offer.discount / 100)) / 1000) * 1000;
};

const savings = (room) => Math.max(0, Number(room.price_per_night || 0) - finalPrice(room));

// Habitaciones disponibles; si ninguna está marcada como tal, se usan todas.
const availableRooms = computed(() => {
    const disponibles = rooms.value.filter((room) => room.status === 'disponible');
    return disponibles.length ? disponibles : rooms.value;
});

// Una diapositiva por habitación disponible (usa su primera imagen como portada).
const slides = computed(() => {
    const conImagen = availableRooms.value.filter(
        (room) => Array.isArray(room.images) && room.images.length > 0
    );
    return conImagen.length ? conImagen : availableRooms.value;
});

const activeRoom = computed(() => slides.value[activeIndex.value] || null);

const stopAutoplay = () => {
    if (timer) {
        clearInterval(timer);
        timer = null;
    }
};

const startAutoplay = () => {
    stopAutoplay();
    if (prefersReducedMotion || isPaused.value || slides.value.length <= 1) return;
    timer = setInterval(() => {
        if (!document.hidden) {
            activeIndex.value = (activeIndex.value + 1) % slides.value.length;
        }
    }, AUTOPLAY_MS);
};

const goTo = (index) => {
    const total = slides.value.length;
    if (!total) return;
    activeIndex.value = ((index % total) + total) % total;
    startAutoplay();
};

const next = () => goTo(activeIndex.value + 1);
const prev = () => goTo(activeIndex.value - 1);

const pause = () => {
    isPaused.value = true;
    stopAutoplay();
};

const resume = () => {
    isPaused.value = false;
    startAutoplay();
};

const loadRooms = async () => {
    isLoading.value = true;
    hasError.value = false;
    try {
        const data = await fetchRooms({ limit: 100 });
        rooms.value = Array.isArray(data) ? data : [];
        activeIndex.value = 0;
        imageErrors.value = {};
        startAutoplay();
    } catch (error) {
        hasError.value = true;
        rooms.value = [];
        console.error('Error al cargar las habitaciones del Home:', error);
    } finally {
        isLoading.value = false;
    }
};

const onTouchStart = (event) => {
    touchStartX = event.changedTouches?.[0]?.clientX ?? 0;
};

const onTouchEnd = (event) => {
    const delta = (event.changedTouches?.[0]?.clientX ?? 0) - touchStartX;
    if (Math.abs(delta) < 50) return;
    delta < 0 ? next() : prev();
};

const handleVisibilityChange = () => {
    if (document.hidden) {
        stopAutoplay();
    } else if (!isPaused.value) {
        startAutoplay();
    }
};

onMounted(async () => {
    document.addEventListener('visibilitychange', handleVisibilityChange);
    await loadRooms();
});

onBeforeUnmount(() => {
    stopAutoplay();
    document.removeEventListener('visibilitychange', handleVisibilityChange);
});
</script>

<template>
    <!-- Hero genérico -->
    <section class="relative w-full overflow-hidden bg-linear-to-br from-slate-900 via-slate-800 to-sky-950 py-24 sm:py-32">
        <div class="mx-auto max-w-5xl px-6 text-center">
            <span class="inline-flex items-center gap-2 rounded-full border border-sky-400/30 bg-sky-500/10 px-4 py-1.5 text-xs font-semibold uppercase tracking-wider text-sky-300">
                <i class="fa-solid fa-hotel"></i>
                <span>Bienvenido</span>
            </span>
            <h1 class="mt-6 text-4xl font-bold tracking-tight text-white sm:text-5xl lg:text-6xl">
                Tu estadía perfecta comienza aquí
            </h1>
            <p class="mx-auto mt-6 max-w-2xl text-base text-slate-300 sm:text-lg">
                Descubre habitaciones cómodas, atención personalizada y un ambiente pensado para tu descanso.
            </p>
            <div class="mt-10 flex flex-wrap items-center justify-center gap-4">
                <RouterLink
                    to="/rooms"
                    class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-6 py-3 text-sm font-semibold text-white shadow-sm hover:bg-sky-500 transition-colors"
                >
                    <span>Ver habitaciones</span>
                    <i class="fa-solid fa-arrow-right text-xs"></i>
                </RouterLink>
                <RouterLink
                    to="/gallery"
                    class="inline-flex items-center gap-2 rounded-lg border border-white/25 bg-white/5 px-6 py-3 text-sm font-semibold text-white hover:bg-white/10 transition-colors"
                >
                    <i class="fa-regular fa-images"></i>
                    <span>Explorar galería</span>
                </RouterLink>
            </div>
        </div>
    </section>

    <!-- Habitaciones destacadas -->
    <section v-if="!hasError" class="py-16 sm:py-20">
        <div class="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <!-- Encabezado -->
            <div class="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                <div>
                    <span
                        class="inline-flex items-center gap-2 rounded-full bg-sky-100 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-sky-700"
                    >
                        <i class="fa-solid fa-bed"></i>
                        Alojamiento
                    </span>
                    <h2 class="mt-3 text-2xl font-bold text-slate-800 sm:text-3xl">
                        Nuestras habitaciones
                    </h2>
                    <p class="mt-2 max-w-2xl text-sm text-slate-500 sm:text-base">
                        Elige la habitación ideal para tu estadía. Aprovecha nuestras ofertas
                        de temporada por tiempo limitado.
                    </p>
                </div>
                <RouterLink
                    to="/rooms"
                    class="inline-flex shrink-0 items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-600 transition-colors hover:bg-slate-100"
                >
                    <span>Ver todas</span>
                    <i class="fa-solid fa-arrow-right text-xs"></i>
                </RouterLink>
            </div>

            <!-- Cargando (esqueletos) -->
            <div
                v-if="isLoading"
                class="mt-10 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3"
            >
                <div
                    v-for="n in 3"
                    :key="`skeleton-${n}`"
                    class="overflow-hidden rounded-2xl border border-slate-100 bg-white shadow-sm"
                >
                    <div class="aspect-[4/3] animate-pulse bg-slate-200"></div>
                    <div class="space-y-3 p-5">
                        <div class="h-4 w-1/2 animate-pulse rounded bg-slate-200"></div>
                        <div class="h-3 w-1/3 animate-pulse rounded bg-slate-100"></div>
                        <div class="h-3 w-full animate-pulse rounded bg-slate-100"></div>
                        <div class="h-9 w-full animate-pulse rounded-lg bg-slate-100"></div>
                    </div>
                </div>
            </div>

            <!-- Sin habitaciones -->
            <div
                v-else-if="availableRooms.length === 0"
                class="mt-10 rounded-2xl border border-slate-100 bg-white p-12 text-center shadow-sm"
            >
                <div
                    class="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-2xl text-slate-400"
                >
                    <i class="fa-solid fa-bed"></i>
                </div>
                <h3 class="mt-4 text-base font-bold text-slate-800">
                    Aún no hay habitaciones disponibles
                </h3>
                <p class="mx-auto mt-1 max-w-md text-sm text-slate-500">
                    Estamos preparando nuevas opciones para tu próxima estadía. Vuelve pronto.
                </p>
            </div>

            <!-- Tarjetas -->
            <div
                v-else
                class="mt-10 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3"
            >
                <article
                    v-for="room in availableRooms"
                    :key="`card-${room.id}`"
                    class="flex flex-col overflow-hidden rounded-xl border border-slate-200 bg-white transition-colors hover:border-slate-300"
                >
                    <div class="aspect-[4/3] bg-slate-100">
                        <img
                            v-if="!imageErrors[room.id] && room.images?.length"
                            :src="getImageUrl(room.images[0])"
                            :alt="`Habitación ${room.room_number}`"
                            loading="lazy"
                            class="h-full w-full object-cover"
                            @error="imageErrors[room.id] = true"
                        />
                        <div
                            v-else
                            class="flex h-full w-full items-center justify-center bg-slate-100 text-slate-400"
                        >
                            <i class="fa-solid fa-bed text-4xl"></i>
                        </div>
                    </div>

                    <div class="flex flex-1 flex-col p-5">
                        <div class="flex items-center justify-between gap-2">
                            <h3 class="text-base font-semibold text-slate-800">
                                {{ formatType(room.type) }}
                            </h3>
                            <span class="text-xs font-medium text-slate-500">
                                #{{ room.room_number }}
                            </span>
                        </div>

                        <p class="mt-1 text-xs text-slate-500">
                            Capacidad: {{ capacityLabel(room.capacity) }}
                        </p>

                        <p
                            v-if="room.description"
                            class="mt-3 line-clamp-2 text-sm text-slate-600"
                        >
                            {{ room.description }}
                        </p>

                        <div class="mt-auto flex items-center justify-between border-t border-slate-100 pt-4 mt-4">
                            <p class="text-base font-bold text-slate-800">
                                {{ formatCurrency(room.price_per_night) }}
                                <span class="text-xs font-normal text-slate-500">/noche</span>
                            </p>
                            <RouterLink
                                :to="`/rooms/${room.id}`"
                                class="rounded-lg bg-slate-800 px-3.5 py-2 text-xs font-semibold text-white hover:bg-slate-700 transition-colors"
                            >
                                Ver detalle
                            </RouterLink>
                        </div>
                    </div>
                </article>
            </div>
        </div>
    </section>
</template>
