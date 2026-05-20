import { useState, useEffect } from 'react';
import { jobService } from '../services/auth';

export const useJobs = () => {
    const [jobs, setJobs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const fetchJobs = async (filters = {}) => {
        try {
            setLoading(true);
            const { limit = 20, role, experience_level } = filters;
            const data = await jobService.getRankedJobs(limit, role, experience_level);
            setJobs(data);
            setError(null);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchJobs();
    }, []);

    const refreshJobs = async () => {
        try {
            await jobService.refreshJobs();
            await fetchJobs();
        } catch (err) {
            setError(err.message);
        }
    };

    return { jobs, loading, error, refreshJobs, refetch: fetchJobs };
};
