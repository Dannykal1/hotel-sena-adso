<script setup>
import { ref, computed, onMounted } from 'vue';
import Swal from 'sweetalert2';
import { fetchRooms, createRoom, updateRoom, deleteRoom, uploadRoomImages } from '../../services/roomService';

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";
const rooms = ref([]);
const isLoading = ref(false);
const isSaving = ref(false);
const isUploading = ref(false);

// Filtros
const searchQuery = ref("");
const statusFilter = ref("");

// Modal y formulario
const isModalOpen = ref(false);
const isEditing = ref(false);
const currentRoomId = ref(null);
const newAmenity = ref("");
const fileInput = ref(null);

const defaultForm = () => ({
    room_number: "",
    type: "estandar",
    description: "",
    price_per_night: "",
    capacity: 2,
    amenities: [],
    status: "disponible",
    images: [],
});

const form = ref(defaultForm());

const roomTypes = ["estandar", "doble", "suite", "Suite Presidencial", "Familiar", "Cabaña"];
const roomStatuses = [
    { value: "disponible", label: "Disponible", badge: "bg-emerald-100 text-emerald-700 border-emerald-200" },
    { value: "ocupada", label: "Ocupada", badge: "bg-amber-100 text-amber-700 border-amber-200" },
    { value: "mantenimiento", label: "Mantenimiento", badge: "bg-rose-100 text-rose-700 border-rose-200" },
];

const getStatusBadge = (status) => {
    return(
        roomStatuses.find((s)=> s.value === status)?.badge ||
        "bg-slate-100 text-slate-700 border-slate-200"
    );
};

const getImagesUrl = (path) => {
    if (!path) return "";
    if (path.startsWith("http")) return path;
    const base = backendUrl.replace(/\/+$/, "");
    return `${base}${path.startsWith("/") ? path : `/${path}`}`;
};

const formatCurrency = (value) => {
    return new Intl.NumberFormat("es-CO", {
        style: "currency",
        currency: "COP",
        maximumFractionDigits:0,
    }).format(Number(value || 0));
};

const filteredRooms = computed(() => {
    return (rooms.value || []).filter((room) => {
        const matchesStatus = !statusFilter.value || room.status === statusFilter.value;
        const query = searchQuery.value.toLowerCase().trim();
        const matchesQuery =
            !query ||
            room.room_number.toLowerCase().includes(query) ||
            room.type.toLowerCase().includes(query) ||
            (room.description && room.description.toLowerCase().includes(query));
        return matchesStatus && matchesQuery;
    });
});

const loadRooms = async () => {
    isLoading.value = true;
    try {
        rooms.value = await fetchRooms();
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al cargar",
            text: error.response?.data?.detail || "No se pudieron obtener las habitaciones",
            confirmButtonColor: "#0284c7",
        })
    }finally{
        isLoading.value = false;
    };
};

const openCreateModal = () => {
    isEditing.value = false;
    currentRoomId.value = null;
    form.value = defaultForm();
    newAmenity.value = "";
    isModalOpen.value = true;
};

const openEditModal = (room) => {
    isEditing.value = true;
    currentRoomId.value = room.id;
    form.value = {
        room_number: room.room_number,
        type: room.type,
        description: room.description,
        price_per_night: room.price_per_night,
        capacity: room.capacity,
        amenities: Array.isArray(room.amenities) ? [...room.amenities] : [],
        status: room.status,
        images: Array.isArray(room.images) ? [...room.images] : [],
    };
    newAmenity.value = "";
    isModalOpen.value = true;
};

const closeModal = () => {
    if(isSaving.value || isUploading.value) return;
    isModalOpen.value = false
};

const addAmenity = () => {
    const val = newAmenity.value.trim();
    if(!val) return;

    if(!Array.isArray(form.value.amenities)){
        form.value.amenities = [];
    }

    if (!form.value.amenities.includes(val)){
        form.value.amenities.push(val);
    }
    newAmenity.value = "";
};

const removeAmenity = (index) => {
    if(Array.isArray(form.value.amenities)){
        form.value.amenities.splice(index, 1)
    }
};

const triggerImageUpload = () => {
    fileInput.value?.click();
}

const handleImageSelected = async (event) => {
    const files = Array.from(event.target.files || []);
    if (files.length === 0) return;

    isUploading.value = true;
    try {
        const uploadedUrls = await uploadRoomImages(files);
        form.value.images.push(...uploadedUrls);
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al subir imágenes",
            text: error.response?.data?.detail || "Verifica que sea JPG, PNG o WEBP (máx. 5 MB).",
            confirmButtonColor: "#0284c7",
        });
    } finally {
        isUploading.value = false;
        event.target.value = "";
    }
};

const removeRoomImages = (index) => {
    if (Array.isArray(form.value.images)) {
        form.value.images.splice(index, 1);
    }
};

const saveRoom = async () => {
    const payload = {
        room_number: String(form.value.room_number || "").trim(),
        type: form.value.type,
        description: String(form.value.description || "").trim(),
        price_per_night: Number(form.value.price_per_night),
        capacity: Number(form.value.capacity),
        amenities: Array.isArray(form.value.amenities) ? [...form.value.amenities] : [],
        status: form.value.status,
        images: Array.isArray(form.value.images) ? [...form.value.images] : [],
    };

    if (!payload.room_number) {
        Swal.fire({
            icon: "warning",
            title: "Número requerido",
            text: "Ingresa el número de la habitación.",
            confirmButtonColor: "#0284c7",
        });
        return;
    }
    if (!Number.isFinite(payload.price_per_night) || payload.price_per_night <= 0) {
        Swal.fire({
            icon: "warning",
            title: "Precio inválido",
            text: "El precio por noche debe ser mayor a cero.",
            confirmButtonColor: "#0284c7",
        });
        return;
    }
    if (!Number.isInteger(payload.capacity) || payload.capacity < 1) {
        Swal.fire({
            icon: "warning",
            title: "Capacidad inválida",
            text: "La capacidad debe ser un número entero de al menos 1 huésped.",
            confirmButtonColor: "#0284c7",
        });
        return;
    }

    isSaving.value = true;
    try {
        if (isEditing.value) {
            await updateRoom(currentRoomId.value, payload);
        } else {
            await createRoom(payload);
        }
        await loadRooms();
        isModalOpen.value = false;
        Swal.fire({
            icon: "success",
            title: isEditing.value ? "Habitación actualizada" : "Habitación creada",
            text: `La habitación #${payload.room_number} se guardó correctamente.`,
            confirmButtonColor: "#0284c7",
        });
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al guardar",
            text: error.response?.data?.detail || "Verifica los datos e intenta nuevamente.",
            confirmButtonColor: "#0284c7",
        });
    } finally {
        isSaving.value = false;
    }
};

const askDeleteRoom = async (room) => {
    const result = await Swal.fire({
        icon: "warning",
        title: "¿Eliminar habitación?",
        text: `Se eliminará la habitación #${room.room_number}. Esta acción no se puede deshacer.`,
        showCancelButton: true,
        confirmButtonText: "Eliminar",
        cancelButtonText: "Cancelar",
        confirmButtonColor: "#dc2626",
        cancelButtonColor: "#64748b",
    });

    if (!result.isConfirmed) return;

    try {
        await deleteRoom(room.id);
        rooms.value = rooms.value.filter((item) => item.id !== room.id);
        Swal.fire({
            icon: "success",
            title: "Habitación eliminada",
            text: `La habitación #${room.room_number} fue eliminada correctamente.`,
            confirmButtonColor: "#0284c7",
        });
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al eliminar",
            text: error.response?.data?.detail || "No se pudo eliminar la habitación.",
            confirmButtonColor: "#0284c7",
        });
    }
};

onMounted(() => {
    loadRooms();
});

</script>

<template>
    <div class="p-4 sm:p-6">
        <!--ENcabezado y boton de crear-->
        <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
                <h2 class="text-2xl font-bold text-slate-800">Gestión de habitaciones</h2>
                <p class="text-sm text-slate-500 mt-1">
                    Administra el inventario de habitaciones, tarifas por noche, amenidades y fotografías de las habitaciones
                </p>
            </div>
            <button
                type="button"
                @click="openCreateModal"
                class="inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4  py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
            >
                <i class="fa-solid fa-plus"></i>
                <span>Nueva Habitación</span>
            </button>
        </div>
        <!--Barra de filtros-->
        <div class="mb-6 rounded-2xl bg-white border border-slate-100 p-4 shadow-sm flex flex-col sm:flex-row gap-3">
            <div class="relative flex-1">
                <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-sm"></i>
                <input
                    v-model="searchQuery"
                    placeholder="Buscar por número, tipo o descripción..."
                    class="w-full rounded-lg border border-slate-300 pl-10 pr-5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                />
            </div>
            <select
                v-model="statusFilter"
                class="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-700 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 sm:w-52"
            >
                <option value="">Todos los estados</option>
                <option v-for="st in roomStatuses" :key="st.value" :value="st.value">
                    {{ st.label }}
                </option>
            </select>
        </div> 
        <!--Loader-->
        <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
            <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
            <p class="text-sm font-medium">Cargando habitaciones...</p>
        </div>
        <!--Estado vacio--> 
        <div 
            v-else-if="filteredRooms.length === 0"
            class="rounded-2xl bg-white border border-slate-100 p-12 text-center shadow-sm"
        >
            <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-400 text-2xl">
                <i class="fa-solid fa-door-closed"></i>
            </div>
            <h3 class="text-base font-semibold text-slate-700">No hay habitaciones para mostrar</h3>
            <p class="mt-1 text-sm text-slate-500">Crea una nueva habitación o ajusta los filtros de búsqueda.</p>
        </div>
        <!--tabla de habitaciones-->
        <div  class="overflow-hidden rounded-2xl bg-white border border-slate-100 shadow-sm ">
            <div class="overflow-x-auto">
                <table class="w-full text-left border-collapse">
                    <thead>
                        <tr>
                            <th class="py-3.5 px-4">Habitación</th>
                            <th class="py-3.5 px-4">Tipo</th>
                            <th class="py-3.5 px-4">Capacidad</th>
                            <th class="py-3.5 px-4">Precio / Noche</th>
                            <th class="py-3.5 px-4">Estado</th>
                            <th class="py-3.5 px-4">Acciones</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100 text-sm">
                        <tr
                            v-for="room in filteredRooms"
                            :key="room.id"
                            class="hover:bg-slate-50/80 transition-colors"
                        >
                            <!--Foto +  Número-->
                            <td class="py-3 px-4">
                                <div class="flex items-center gap-3">
                                    <div class="h-16 w-16 rounded-lg bg-slate-100 border border-slate-200 overflow-hidden shrink-0 flex items-center justify-center">
                                        <img
                                            v-if="room.images && room.images.length > 0"
                                            :src="getImagesUrl(room.images[0])"
                                            alt="Foto habitacion"
                                            class="h-full w-full object-cover"
                                        />
                                        <i v-else class="fa-solid fa-bed text-slate-400"></i>
                                    </div>
                                    <div>
                                        <span class="font-bold text-slate-800"># {{ room.room_number }}</span>
                                        <p class="text-xs text-slate-400 line-clamp-1">
                                            {{ room.description || "Sin descripcion" }}
                                        </p>
                                    </div>
                                </div>
                            </td>
                            <!--Tipo-->
                            <td class="py-3 px-4 font-medium text-slate-700">
                                {{ room.type }}
                            </td>
                            <!--Capacidad-->
                            <td class="py-3 px-4 text-slate-600">
                               <span>
                                <i class="fa-solid fa-user-group text-xs text-slate-400"></i>
                                {{ room.capacity }} {{ room.capacity === 1 ? "persona:" : "personas" }}
                               </span> 
                            </td>
                            <!--Precio-->
                            <td class="py-3 px-4 font-semibold text-slate-800">
                               {{ formatCurrency(room.price_per_night) }} 
                            </td>
                            <!--Estado-->
                            <td class="py-3 px-4">
                                <span
                                    class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize"
                                    :class="getStatusBadge(room.status)"
                                >
                                    {{ room.status }}
                                </span>
                            </td>
                            <!--Acciones-->
                            <td class="py-3 px-4 text-right space-x-2">
                                <button
                                    type="button"
                                    @click="openEditModal(room)"
                                    title="Editar habitación"
                                    class="rounded-lg p-2 text-sky-600 hover:bg-sky-50 transition-colors"
                                >
                                    <i class="fa-solid fa-pen-to-square"></i>
                                </button>
                                <button
                                    type="button"
                                    @click="askDeleteRoom(room)"
                                    title="Eliminar habitación"
                                    class="rounded-lg p-2 text-rose-600 hover:bg-rose-50 transition-colors"
                                >
                                    <i class="fa-solid fa-trash-can"></i>
                                </button>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
        <!--Modal crear / crear habitaciones-->
        <div
            v-if="isModalOpen"
            class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-sm p-4 overflow-y-auto"
        >
            <div class="w-full max-w-2xl rounded-2xl bg-white shadow-2xl border border-slate-100 overflow-hidden my-8">
                <!--header modal-->
                <div class="flex items-center justify-between border-b border-slate-100 px-6 py-4 bg-slate-50">
                    <h3 class="text-lg font-bold text-slate-800">
                        {{ isEditing ? `Editar Habitacion #${form.room_number}` : "Registrar Nueva Habitacion" }}
                    </h3>
                    <button
                        type="button"
                        @click="closeModal"
                        class="rounded-lg p-1.5 text-slate-400 hover:bg-slate-200 hover:text-slate-700 transition-colors"
                    >
                        <i class="fa-solid fa-xmark text-lg"></i>
                    </button>
                </div>
                <!--Formulario de la modal-->
                <form @submit.prevent="saveRoom" class="p-6 space-y-4 max-h-[80vh] overflow-y-auto">
                    <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
                        <!--Número de habitación-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Número *
                            </label>
                            <input
                                v-model="form.room_number"
                                type="text"
                                placeholder="ej. 101"
                                required
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            />
                        </div>
                        <!--Tipo-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Tipo *
                            </label>
                            <select
                                v-model="form.type"
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 bg-white"
                            >
                                <option v-for="t in roomTypes" :key="t" :value="t">{{ t }}</option>
                            </select>
                        </div>
                        <!--Estado-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Estado *
                            </label>
                            <select
                                v-model="form.status"
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 bg-white"
                            >
                                <option v-for="st in roomStatuses" :key="st.value" :value="st.value">{{ st.label }}</option>
                            </select>
                        </div>
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                        <!--Precio por noche-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Precio por noche (COP) *
                            </label>
                            <input
                                v-model="form.price_per_night"
                                type="number"
                                min="1"
                                step="any"
                                placeholder="150000"
                                required
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            />
                        </div>
                        <!--Capacidad-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Capacidad (Huéspedes) *
                            </label>
                            <input
                                v-model="form.capacity"
                                type="number"
                                min="1"
                                max="20"
                                step="any"
                                required
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            />
                        </div>
                        <!--Descripcion-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Descripción
                            </label>
                            <textarea
                                v-model="form.description"
                                rows="2"
                                placeholder="Detalles de vista, camas, tamaño, etc."
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            >
                            </textarea>
                        </div>
                        <!--Amenidades-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                amenidades
                            </label>
                            <div class="flex gap-2">
                                <input
                                    @keydown.enter.prevent = "addAmenity"
                                    v-model="newAmenity"
                                    type="text"
                                    placeholder="Ej. Wifi, Aire acondicionado, Tv, Jacuzzi..."
                                    class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                                />
                                <button
                                    @click="addAmenity"
                                    type="button"
                                    class="rounded-lg bg-slate-100 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-sky-600 hover:text-white transition-colors"
                                >
                                    Agregar
                                </button>
                            </div>
                            <div v-if="form.amenities.length > 0" class="mt-2.5 flex flex-wrap gap-2">
                                <span
                                    v-for="(item, idx) in form.amenities"
                                    :key="idx"
                                    class="inline-flex items-center gap-1.5 rounded-full bg-sky-50 border border-sky-200 px-3 py-1 text-xs font-medium text-sky-700"
                                >
                                    <span>{{ item }}</span>
                                    <button
                                        @click="removeAmenity(idx)"
                                        type="button"
                                        class="text-sky-400 hover:text-red-500"
                                    >
                                        <i class="fa-solid fa-xmark"></i>
                                    </button>
                                </span>
                            </div>
                        </div>
                    </div>
                    <!--Imágenes de la habitación-->
                    <div class="space-y-2">
                        <div class="flex items-center justify-between">
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide">
                                Fotografías de la habitación
                            </label>
                            <button
                                type="button"
                                @click="triggerImageUpload"
                                :disabled="isUploading"
                                class="inline-flex items-center gap-1.5 rounded-lg border border-sky-200 bg-sky-50 px-3 py-1.5 text-xs font-semibold text-sky-700 hover:bg-sky-600 hover:text-white disabled:opacity-60 transition-colors"
                            >
                                <i v-if="isUploading" class="fa-solid fa-circle-notch fa-spin"></i>
                                <i v-else class="fa-solid fa-cloud-arrow-up"></i>
                                <span>{{ isUploading ? "Subiendo..." : "Subir imagen" }}</span>
                            </button>
                        </div>
                        <input
                            class="hidden"
                            type="file"
                            multiple
                            accept="image/jpeg,image/png,image/webp"
                            ref="fileInput"
                            @change="handleImageSelected"
                        />
                        <div
                            v-if="form.images.length === 0"
                            class="rounded-xl border-2 border-dashed border-slate-200 p-6 text-center text-xs text-slate-400"
                        >
                            No hay imágenes cargadas para esta habitación
                        </div>
                        <div v-else class="grid grid-cols-3 sm:grid-cols-4 gap-3">
                            <div
                                v-for="(imgUrl, idx) in form.images"
                                :key="idx"
                                class="group relative aspect-video rounded-lg border border-slate-200 overflow-hidden bg-slate-100"
                            >
                                <img :src="getImagesUrl(imgUrl)" alt="Vista previa" class="h-full w-full object-cover"/>
                                <button
                                    type="button"
                                    @click="removeRoomImages(idx)"
                                    class="absolute top-1 right-1 flex h-6 w-6 items-center justify-center rounded-full bg-red-600 text-white text-xs opacity-90 hover:opacity-100 shadow"
                                    title="Remover imagen"
                                >
                                    <i class="fa-solid fa-xmark"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                    <!--Acciones del modal-->
                    <div class="flex items-center justify-end gap-2 border-t border-slate-100 pt-4">
                        <button
                            type="button"
                            @click="closeModal"
                            :disabled="isSaving"
                            class="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-50 disabled:opacity-60 transition-colors"
                        >
                            Cancelar
                        </button>
                        <button
                            type="submit"
                            :disabled="isSaving || isUploading"
                            class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700 disabled:opacity-60 transition-colors"
                        >
                            <i v-if="isSaving" class="fa-solid fa-circle-notch fa-spin"></i>
                            <i v-else class="fa-solid fa-floppy-disk"></i>
                            <span>{{ isSaving ? "Guardando..." : isEditing ? "Guardar cambios" : "Crear habitación" }}</span>
                        </button>
                    </div>
                </form>
            </div>

        </div>
    </div>
</template> 