import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import Navbar from '../components/common/Navbar';
import { useJobs } from '../hooks/useJobs';
import { applicationService } from '../services/auth';
import { Briefcase, MapPin, Building2, RefreshCw, Bookmark, ExternalLink } from 'lucide-react';

export default function Jobs() {
    const { jobs, loading, error, refreshJobs, refetch } = useJobs();
    const [saving, setSaving] = useState({});
    const [filters, setFilters] = useState({
        role: '',
        experience_level: ''
    });

    const handleFilterChange = (e) => {
        const { name, value } = e.target;
        setFilters(prev => ({ ...prev, [name]: value }));
    };

    const applyFilters = () => {
        refetch(filters);
    };

    const getMatchScoreColor = (score) => {
        if (score >= 80) return 'text-green-600 bg-green-100';
        if (score >= 60) return 'text-blue-600 bg-blue-100';
        if (score >= 40) return 'text-yellow-600 bg-yellow-100';
        return 'text-red-600 bg-red-100';
    };

    const handleSaveJob = async (job) => {
        setSaving({ ...saving, [job.id]: true });
        try {
            await applicationService.create({
                job_id: job.id,
                resume_id: 'latest', // In production, get from user's latest resume
                status: 'saved'
            });
            alert('Job saved successfully!');
        } catch (err) {
            alert(err.response?.data?.detail || 'Failed to save job');
        } finally {
            setSaving({ ...saving, [job.id]: false });
        }
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-gray-50">
                <Navbar />
                <div className="max-w-7xl mx-auto px-4 py-12 flex items-center justify-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50">
            <Navbar />

            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-8 gap-4">
                    <div>
                        <h1 className="text-3xl font-bold text-gray-900">AI-Ranked Jobs</h1>
                        <p className="text-gray-600 mt-2">Jobs matched to your skills and experience</p>
                    </div>
                    <div className="flex gap-2">
                        <button onClick={refreshJobs} className="btn-outline flex items-center gap-2">
                            <RefreshCw className="w-5 h-5" />
                            Refresh
                        </button>
                    </div>
                </div>

                {/* Filter Bar */}
                <div className="bg-white p-4 rounded-lg shadow-sm border border-gray-200 mb-8 flex flex-col md:flex-row gap-4 items-end">
                    <div className="flex-1 w-full">
                        <label className="block text-sm font-medium text-gray-700 mb-1">Job Role</label>
                        <input
                            type="text"
                            name="role"
                            value={filters.role}
                            onChange={handleFilterChange}
                            placeholder="e.g. Frontend Developer"
                            className="input w-full"
                        />
                    </div>
                    <div className="w-full md:w-64">
                        <label className="block text-sm font-medium text-gray-700 mb-1">Experience Level</label>
                        <select
                            name="experience_level"
                            value={filters.experience_level}
                            onChange={handleFilterChange}
                            className="input w-full"
                        >
                            <option value="">All Levels</option>
                            <option value="Entry Level">Entry Level</option>
                            <option value="Mid Level">Mid Level</option>
                            <option value="Senior Level">Senior Level</option>
                            <option value="Lead">Lead</option>
                            <option value="Manager">Manager</option>
                        </select>
                    </div>
                    <button onClick={applyFilters} className="btn-primary">
                        Apply Filters
                    </button>
                </div>

                {error && (
                    <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 flex flex-col items-start gap-3">
                        <p>{error}</p>
                        {error.includes('upload a resume') && (
                            <Link to="/resumes" className="btn-primary">
                                Upload Resume
                            </Link>
                        )}
                    </div>
                )}

                <div className="space-y-4">
                    {jobs.map((job) => (
                        <div key={job.id} className="card hover:shadow-lg transition-shadow">
                            <div className="flex justify-between items-start mb-4">
                                <div className="flex-1">
                                    <div className="flex items-start gap-3 mb-2">
                                        <h3 className="text-xl font-semibold text-gray-900">{job.title}</h3>
                                        <span className={`badge ${getMatchScoreColor(job.match_score)}`}>
                                            {job.match_score}% Match
                                        </span>
                                    </div>

                                    <div className="flex flex-wrap items-center gap-4 text-gray-600 mb-3">
                                        <div className="flex items-center gap-1">
                                            <Building2 className="w-4 h-4" />
                                            <span>{job.company}</span>
                                        </div>
                                        <div className="flex items-center gap-1">
                                            <MapPin className="w-4 h-4" />
                                            <span>{job.location}</span>
                                        </div>
                                        {job.remote && (
                                            <span className="badge badge-info">Remote</span>
                                        )}
                                    </div>

                                    <p className="text-gray-700 mb-4 line-clamp-3">{job.description}</p>

                                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 mb-4">
                                        <p className="text-sm text-blue-900">
                                            <strong>Why it's a good match:</strong> {job.match_explanation}
                                        </p>
                                    </div>
                                </div>
                            </div>

                            <div className="flex gap-3">
                                <button
                                    onClick={() => handleSaveJob(job)}
                                    disabled={saving[job.id]}
                                    className="btn-outline flex items-center gap-2"
                                >
                                    <Bookmark className="w-4 h-4" />
                                    {saving[job.id] ? 'Saving...' : 'Save Job'}
                                </button>
                                <a
                                    href={job.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="btn-primary flex items-center gap-2"
                                >
                                    <ExternalLink className="w-4 h-4" />
                                    View Job
                                </a>
                            </div>
                        </div>
                    ))}

                    {jobs.length === 0 && !loading && (
                        <div className="text-center py-12">
                            <Briefcase className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                            <h3 className="text-lg font-medium text-gray-900 mb-2">No jobs found</h3>
                            <p className="text-gray-600">Try refreshing or updating your preferences</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
