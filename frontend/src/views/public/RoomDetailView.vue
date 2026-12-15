<script setup>
import { ref, computed, watch } from 'vue';
import { useRoute } from 'vue-router';
import Swal from 'sweetalert2';
import { fetchRoomById } from '../../services/roomService';
import { fetchConfig } from '../../services/configService';

const route = useRoute();

const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000';

const room = ref(null);
const site = ref({});
const isLoading = ref(true);
const hasError = ref(false);
const activeImage = ref(0);
const imageErrors = ref({});

const typeLabels = {
    estandar: 'Estándar',
    doble: 'Doble',
    suite: 'Suite',
    familiar: 'Familiar',
    cabaña: 'Cabaña',
    'suite presidencial': 'Suite Presidencial',
};

const statusStyles = {
    disponible: 'bg-emerald-100 text-emerald-700 border-emerald-200',
    ocupada: 'bg-amber-100 text-amber-700 border-amber-200',
    mantenimiento: 'bg-rose-100 text-rose-700 border-rose-200',
};

const formatType = (type) => {
    const key = String(type || '').trim().toLowerCase();
    return typeLabels[key] || type || 'Habitación';
};

const formatStatus = (status) => {
    const value = String(status || 'disponible').trim().toLowerCase();
    return value.charAt(0).toUpperCase() + value.slice(1);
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

const images = computed(() => {
    const list = Array.isArray(room.value?.images) ? room.value.images : [];
    return list.filter((image) => !imageErrors.value[image]);
});

const currentImage = computed(() => images.value[activeImage.value] || '');

const phoneDigits = computed(() => String(site.value?.phone || '').replace(/\D/g, ''));

const reserveLink = computed(() => {
    if (!phoneDigits.value || !room.value) return '';
    const message = `Hola, quiero reservar la habitación ${room.value.room_number} (${formatType(room.value.type)}).`;
    return `https://wa.me/${phoneDigits.value}?text=${encodeURIComponent(message)}`;
});

const loadRoom = async () => {
    isLoading.value = true;
    hasError.value = false;
    activeImage.value = 0;
    imageErrors.value = {};
    try {
        room.value = await fetchRoomById(route.params.room_id);
    } catch (error) {
        hasError.value = true;
        room.value = null;
        console.error('Error al cargar la habitación:', error);
    } finally {
        isLoading.value = false;
    }
};

const loadSite = async () => {
    try {
        site.value = await fetchConfig();
    } catch (error) {
        console.log('No se pudo cargar la configuración del sitio:', error);
    }
};

const handleReserve = () => {
    if (reserveLink.value) {
        window.open(reserveLink.value, '_blank', 'noopener');
        return;
    }
    Swal.fire({
        icon: 'info',
        title: 'Reserva',
        text: 'Comunícate con recepción para reservar esta habitación.',
        confirmButtonColor: '#0284c7',
    });
};

watch(() => route.params.room_id, loadRoom, { immediate: true });
loadSite();
</script>

<template>
    <div class="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <!-- Cargando -->
        <div
            v-if="isLoading"
            class="flex flex-col items-center justify-center py-20 text-slate-500"
        >
            <i class="fa-solid fa-circle-notch fa-spin mb-3 text-3xl text-sky-600"></i>
            <p class="text-sm font-medium">Cargando información de la habitación...</p>
        </div>

        <!-- Error -->
        <div
            v-else-if="hasError"
            class="rounded-2xl border border-slate-100 bg-white p-12 text-center shadow-sm"
        >
            <div
                class="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-red-50 text-2xl text-red-500"
            >
                <i class="fa-solid fa-triangle-exclamation"></i>
            </div>
            <h2 class="mt-4 text-base font-bold text-slate-800">
                No pudimos cargar la habitación
            </h2>
            <p class="mx-auto mt-1 max-w-md text-sm text-slate-500">
                Verifica que la habitación exista e inténtalo de nuevo.
            </p>
            <div class="mt-6 flex flex-wrap items-center justify-center gap-3">
                <button
                    type="button"
                    @click="loadRoom"
                    class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-sky-700"
                >
                    <i class="fa-solid fa-rotate-right"></i>
                    <span>Reintentar</span>
                </button>
                <RouterLink
                    to="/"
                    class="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-600 transition-colors hover:bg-slate-50"
                >
                    <span>Volver al inicio</span>
                </RouterLink>
            </div>
        </div>

        <!-- Contenido -->
        <template v-else-if="room">
            <!-- Encabezado -->
            <div class="mb-6">
                <RouterLink
                    to="/"
                    class="inline-flex items-center gap-2 text-sm font-medium text-slate-500 transition-colors hover:text-sky-600"
                >
                    <i class="fa-solid fa-arrow-left text-xs"></i>
                    <span>Volver al inicio</span>
                </RouterLink>

                <div class="mt-4 flex flex-wrap items-center gap-3">
                    <span
                        class="inline-flex items-center gap-2 rounded-full border border-sky-200 bg-sky-50 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-sky-700"
                    >
                        <i class="fa-solid fa-door-open"></i>
                        Habitación {{ room.room_number }}
                    </span>
                    <span
                        class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize"
                        :class="statusStyles[String(room.status || '').toLowerCase()] || 'bg-slate-100 text-slate-700 border-slate-200'"
                    >
                        {{ formatStatus(room.status) }}
                    </span>
                </div>

                <h1 class="mt-3 text-3xl font-bold text-slate-800 sm:text-4xl">
                    {{ formatType(room.type) }}
                </h1>
            </div>

            <div class="grid grid-cols-1 gap-6 lg:grid-cols-3">
                <!-- Galería -->
                <div class="lg:col-span-2">
                    <div
                        class="relative aspect-[4/3] overflow-hidden rounded-2xl border border-slate-100 bg-slate-100 shadow-sm"
                    >
                        <img
                            v-if="currentImage"
                            :src="getImageUrl(currentImage)"
                            :alt="`Habitación ${room.room_number} — ${formatType(room.type)}`"
                            class="h-full w-full object-cover object-center"
                            @error="imageErrors[currentImage] = true"
                        />
                        <div
                            v-else
                            class="flex h-full w-full items-center justify-center bg-linear-to-br from-slate-200 to-slate-300"
                        >
                            <i class="fa-solid fa-bed text-6xl text-slate-400"></i>
                        </div>
                    </div>

                    <!-- Miniaturas -->
                    <div
                        v-if="images.length > 1"
                        class="mt-3 grid grid-cols-4 gap-3 sm:grid-cols-5"
                    >
                        <button
                            v-for="(image, index) in images"
                            :key="image"
                            type="button"
                            @click="activeImage = index"
                            :aria-label="`Ver imagen ${index + 1} de la habitación ${room.room_number}`"
                            class="aspect-[4/3] overflow-hidden rounded-lg border bg-slate-100 transition-all"
                            :class="index === activeImage
                                ? 'border-sky-500 ring-2 ring-sky-200'
                                : 'border-slate-200 hover:border-sky-300'"
                        >
                            <img
                                :src="getImageUrl(image)"
                                :alt="`Miniatura ${index + 1} de la habitación ${room.room_number}`"
                                loading="lazy"
                                class="h-full w-full object-cover"
                            />
                        </button>
                    </div>

                    <!-- Descripción -->
                    <div class="mt-6 rounded-2xl border border-slate-100 bg-white p-6 shadow-sm">
                        <h2 class="text-base font-bold text-slate-800">Descripción</h2>
                        <p class="mt-2 text-sm leading-relaxed text-slate-600">
                            {{ room.description || 'Esta habitación no tiene una descripción registrada.' }}
                        </p>

                        <div class="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
                            <div class="rounded-xl border border-slate-100 bg-slate-50 p-4">
                                <p class="text-xs font-bold uppercase tracking-wide text-slate-500">
                                    Capacidad
                                </p>
                                <p class="mt-1 inline-flex items-center gap-2 text-sm font-semibold text-slate-800">
                                    <i class="fa-solid fa-user-group text-sky-600"></i>
                                    {{ capacityLabel(room.capacity) }}
                                </p>
                            </div>
                            <div class="rounded-xl border border-slate-100 bg-slate-50 p-4">
                                <p class="text-xs font-bold uppercase tracking-wide text-slate-500">
                                    Precio por noche
                                </p>
                                <p class="mt-1 inline-flex items-center gap-2 text-sm font-semibold text-slate-800">
                                    <i class="fa-solid fa-tag text-sky-600"></i>
                                    {{ formatCurrency(room.price_per_night) }}
                                </p>
                            </div>
                            <div class="rounded-xl border border-slate-100 bg-slate-50 p-4">
                                <p class="text-xs font-bold uppercase tracking-wide text-slate-500">
                                    Estado
                                </p>
                                <p class="mt-1 inline-flex items-center gap-2 text-sm font-semibold capitalize text-slate-800">
                                    <i class="fa-solid fa-circle-check text-sky-600"></i>
                                    {{ formatStatus(room.status) }}
                                </p>
                            </div>
                        </div>
                    </div>

                    <!-- Amenidades -->
                    <div
                        v-if="room.amenities?.length"
                        class="mt-6 rounded-2xl border border-slate-100 bg-white p-6 shadow-sm"
                    >
                        <h2 class="text-base font-bold text-slate-800">Amenidades</h2>
                        <div class="mt-3 flex flex-wrap gap-2">
                            <span
                                v-for="amenity in room.amenities"
                                :key="amenity"
                                class="inline-flex items-center gap-1.5 rounded-full border border-sky-200 bg-sky-50 px-3 py-1 text-xs font-medium text-sky-700"
                            >
                                <i class="fa-solid fa-check text-[10px]"></i>
                                {{ amenity }}
                            </span>
                        </div>
                    </div>
                </div>

                <!-- Resumen / reserva -->
                <div class="lg:col-span-1">
                    <div
                        class="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm lg:sticky lg:top-24"
                    >
                        <p class="text-xs font-bold uppercase tracking-wide text-slate-500">
                            Desde
                        </p>
                        <p class="mt-1 text-3xl font-bold text-slate-800">
                            {{ formatCurrency(room.price_per_night) }}
                            <span class="text-sm font-medium text-slate-500">/noche</span>
                        </p>

                        <ul class="mt-5 space-y-3 text-sm text-slate-600">
                            <li class="flex items-center gap-2.5">
                                <i class="fa-solid fa-door-open text-sky-600"></i>
                                <span>Habitación {{ room.room_number }}</span>
                            </li>
                            <li class="flex items-center gap-2.5">
                                <i class="fa-solid fa-user-group text-sky-600"></i>
                                <span>{{ capacityLabel(room.capacity) }}</span>
                            </li>
                            <li class="flex items-center gap-2.5">
                                <i class="fa-solid fa-clock text-sky-600"></i>
                                <span>
                                    Check-in: {{ site.check_in_time || '15:00' }} |
                                    Check-out: {{ site.check_out_time || '11:00' }}
                                </span>
                            </li>
                            <li v-if="site.address" class="flex items-start gap-2.5">
                                <i class="fa-solid fa-location-dot mt-0.5 text-sky-600"></i>
                                <span>{{ site.address }}</span>
                            </li>
                        </ul>

                        <button
                            v-if="reserveLink"
                            type="button"
                            @click="handleReserve"
                            class="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-sky-700"
                        >
                            <i class="fa-brands fa-whatsapp"></i>
                            <span>Reservar por WhatsApp</span>
                        </button>
                        <button
                            v-else
                            type="button"
                            @click="handleReserve"
                            class="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-sky-700"
                        >
                            <i class="fa-solid fa-calendar-check"></i>
                            <span>Reservar</span>
                        </button>

                        <RouterLink
                            to="/"
                            class="mt-3 inline-flex w-full items-center justify-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-600 transition-colors hover:bg-slate-50"
                        >
                            <span>Volver al inicio</span>
                        </RouterLink>

                        <p
                            v-if="site.email"
                            class="mt-4 text-center text-xs text-slate-400"
                        >
                            ¿Dudas? Escríbenos a
                            <a
                                :href="`mailto:${site.email}`"
                                class="font-semibold text-sky-600 hover:underline"
                            >{{ site.email }}</a>
                        </p>
                    </div>
                </div>
            </div>
        </template>
    </div>
</template>
