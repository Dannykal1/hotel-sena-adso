import { createRouter, createWebHistory } from 'vue-router';
// Layouts
import PublicLayout from '../layouts/PublicLayout.vue';
import AuthLayout from '../layouts/AuthLayout.vue';
import AdminLayout from '../layouts/AdminLayout.vue';
// Views
import HomeView from '../views/public/HomeView.vue';
import RoomsView from '../views/public/RoomsView.vue';
import RoomDetailView from '../views/public/RoomDetailView.vue';
import GalleryView from '../views/public/GalleryView.vue';
import LoginView from '../views/auth/LoginView.vue';

const routes = [
    // PÚBLICO
    {
        path: '/',
        component: PublicLayout,
        children: [
            { path: '', alias: 'home', name: 'home', component: HomeView },
            { path: 'gallery', name: 'home-gallery', component: GalleryView },
            { path: 'rooms', name: 'rooms', component: RoomsView },
            { path: 'rooms/:room_id', name: 'room-detail', component: RoomDetailView },
        ]
    },
    // AUTH
    {
        path: "/",
        component: AuthLayout,
        children: [
            { path: 'login', name: 'login', component: LoginView },//carga dinamica
            { path: 'register', name: 'register', component: () => import('../views/auth/RegisterView.vue') },//carga perezosa
            { path: 'forgot-password', name: 'forgot-password', component: () => import('../views/auth/ForgotPasswordView.vue') },//carga perezosa
            { path: 'reset-password', name: 'reset-password', component: () => import('../views/auth/ResetPasswordView.vue') }//carga perezosa
        ]
    },
    /*
    // USUARIOS
    {

    },
    */
    // ADMIN
    {
        path: '/admin',
        component: AdminLayout,
        redirect: '/admin/dashboard',
        children: [
            {
                path: 'dashboard',
                name: 'admin-dashboard',
                component: () => import('../views/admin/DashboardView.vue'),
            },
            {
                path: 'gallery',
                name: 'admin-gallery',
                component: () => import('../views/admin/GalleryAdminView.vue'),
            },
            {
                path: 'reservations',
                name: 'admin-reservations',
                component: () => import('../views/admin/ReservationsAdminView.vue'),
            },
            {
                path: 'rooms',
                name: 'admin-rooms',
                component: () => import('../views/admin/RoomsView.vue'),
            },
            {
                path: 'users',
                name: 'admin-users',
                component: () => import('../views/admin/UsersAdminView.vue'),
            },
            {
                path: 'config',
                name: 'admin-config',
                component: () => import('../views/admin/ConfigView.vue'),
            },
        ]
    }
];

const router = createRouter({
    history: createWebHistory(),
    routes
});

// Protege el panel de administración: exige sesión y rol Admin.
router.beforeEach((to) => {
    if (!to.path.startsWith('/admin')) return true;

    const token = localStorage.getItem('token');
    const role = localStorage.getItem('role');

    if (!token || role !== 'Admin') {
        return { name: 'login', query: { redirect: to.fullPath } };
    }

    return true;
});

export default router;