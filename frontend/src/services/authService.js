import apiClient from "../api/apiClient"

//Login
export const login = async (credentials) => {
    const formData = new URLSearchParams();
    formData.append("username", credentials.username);
    formData.append("password", credentials.password);

    const response = await apiClient.post("/auth/login", formData, {
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });

    const { access_token, refresh_token, token_type } = response.data

    localStorage.setItem("token", access_token);
    localStorage.setItem("refresh_token", refresh_token)
    localStorage.setItem("token_type", token_type)

    return response.data
};

export const getUserProfile = async () => {
    const response = await apiClient.get("/users/me")
    return response.data;
};
export const getUserPerfile = getUserProfile;

export const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("token_type")
    localStorage.removeItem("role");
};

//Registro de usuario (invitado)
export const register = async (userData) => {
    const response = await apiClient.post("/auth/register", userData);
    return response.data;
};

//Funcion para cuando olvido la contraseña
export const forgotPassword = async (email) => {
    const response = await apiClient.post("/auth/forgot-password", { email });
    return response.data;
};

//Restablecer contraseña con token
export const resetPassword = async (token, newPassword) => {
    const response = await apiClient.post("/auth/reset-password", {
        token,
        new_password: newPassword,
    });
    return response.data;
}