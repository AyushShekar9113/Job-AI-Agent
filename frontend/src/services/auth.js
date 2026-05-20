import api from './api';

export const authService = {
    async register(userData) {
        const response = await api.post('/auth/register', userData);
        return response.data;
    },

    async login(email, password) {
        const formData = new FormData();
        formData.append('username', email);
        formData.append('password', password);

        const response = await api.post('/auth/login', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });

        const { access_token } = response.data;
        localStorage.setItem('token', access_token);
        return access_token;
    },

    async getCurrentUser() {
        const response = await api.get('/auth/me');
        return response.data;
    },

    logout() {
        localStorage.removeItem('token');
    },

    isAuthenticated() {
        return !!localStorage.getItem('token');
    },
};

export const userService = {
    async getPreferences() {
        const response = await api.get('/users/preferences');
        return response.data;
    },

    async updatePreferences(preferences) {
        const response = await api.put('/users/preferences', preferences);
        return response.data;
    },

    async getProfile() {
        const response = await api.get('/users/profile');
        return response.data;
    },
};

export const resumeService = {
    async upload(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await api.post('/resumes/upload', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });
        return response.data;
    },

    async getAll() {
        const response = await api.get('/resumes');
        return response.data;
    },

    async getById(id) {
        const response = await api.get(`/resumes/${id}`);
        return response.data;
    },

    async delete(id) {
        await api.delete(`/resumes/${id}`);
    },
};

export const jobService = {
    async getRankedJobs(limit = 20, role = '', experience_level = '') {
        let queryString = `?limit=${limit}`;
        if (role) queryString += `&role=${encodeURIComponent(role)}`;
        if (experience_level) queryString += `&experience_level=${encodeURIComponent(experience_level)}`;

        const response = await api.get(`/jobs${queryString}`);
        return response.data;
    },

    async getById(id) {
        const response = await api.get(`/jobs/${id}`);
        return response.data;
    },

    async refreshJobs() {
        const response = await api.post('/jobs/refresh');
        return response.data;
    },
};

export const applicationService = {
    async create(applicationData) {
        const response = await api.post('/applications', applicationData);
        return response.data;
    },

    async getAll(statusFilter = null) {
        const url = statusFilter ? `/applications?status_filter=${statusFilter}` : '/applications';
        const response = await api.get(url);
        return response.data;
    },

    async update(id, updateData) {
        const response = await api.patch(`/applications/${id}`, updateData);
        return response.data;
    },

    async generateCoverLetter(id) {
        const response = await api.post(`/applications/${id}/cover-letter`);
        return response.data;
    },

    async getStats() {
        const response = await api.get('/applications/stats');
        return response.data;
    },
};

export const analyticsService = {
    async getWeekly(limit = 4) {
        const response = await api.get(`/analytics/weekly?limit=${limit}`);
        return response.data;
    },

    async generate() {
        const response = await api.post('/analytics/generate');
        return response.data;
    },
};
