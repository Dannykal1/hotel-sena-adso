import apiClient from '@/api/apiClient'

export const fetchConfig = async () => {
    const response = await apiClient.get('/config');
    return response.data;
}

export const saveConfig = async () => {
    const response = await apiClient.put('/config', data);
    return response.data;
}

export const uploadLogo = async (formData) => {
    const response = await apiClient.post('/config/logo', formData, {
        headers: {
            'Content-Type': undefined
        },
    });
    return response.data;
}