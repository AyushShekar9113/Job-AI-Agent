import { useState, useEffect } from 'react';
import Navbar from '../components/common/Navbar';
import { resumeService, userService } from '../services/auth';
import { Upload, FileText, Save } from 'lucide-react';

export default function Settings() {
    const [preferences, setPreferences] = useState({
        target_roles: [],
        locations: [],
        remote_only: false,
        experience_level: '',
        salary_min: '',
        keywords: []
    });
    const [uploading, setUploading] = useState(false);
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState('');

    useEffect(() => {
        fetchPreferences();
    }, []);

    const fetchPreferences = async () => {
        try {
            const data = await userService.getPreferences();
            setPreferences(data);
        } catch (err) {
            console.error('Failed to fetch preferences:', err);
        }
    };

    const handleFileUpload = async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        setUploading(true);
        setMessage('');

        try {
            await resumeService.upload(file);
            setMessage('Resume uploaded and parsed successfully!');
        } catch (err) {
            setMessage(err.response?.data?.detail || 'Failed to upload resume');
        } finally {
            setUploading(false);
        }
    };

    const handleSavePreferences = async () => {
        setSaving(true);
        setMessage('');

        try {
            await userService.updatePreferences(preferences);
            setMessage('Preferences saved successfully!');
        } catch (err) {
            setMessage('Failed to save preferences');
        } finally {
            setSaving(false);
        }
    };

    const handleArrayInput = (field, value) => {
        const array = value.split(',').map(item => item.trim()).filter(Boolean);
        setPreferences({ ...preferences, [field]: array });
    };

    return (
        <div className="min-h-screen bg-gray-50">
            <Navbar />

            <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                <h1 className="text-3xl font-bold text-gray-900 mb-8">Settings</h1>

                {message && (
                    <div className={`mb-6 p-4 rounded-lg ${message.includes('success') ? 'bg-green-50 border border-green-200 text-green-700' : 'bg-red-50 border border-red-200 text-red-700'}`}>
                        {message}
                    </div>
                )}

                {/* Resume Upload */}
                <div className="card mb-8">
                    <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center gap-2">
                        <FileText className="w-6 h-6" />
                        Upload Resume
                    </h2>
                    <p className="text-gray-600 mb-4">
                        Upload your resume (PDF or DOCX) to enable AI-powered job matching
                    </p>
                    <label className="btn-primary inline-flex items-center gap-2 cursor-pointer">
                        <Upload className="w-5 h-5" />
                        {uploading ? 'Uploading...' : 'Choose File'}
                        <input
                            type="file"
                            accept=".pdf,.docx,.doc"
                            onChange={handleFileUpload}
                            disabled={uploading}
                            className="hidden"
                        />
                    </label>
                </div>

                {/* Job Preferences */}
                <div className="card">
                    <h2 className="text-xl font-semibold text-gray-900 mb-6 flex items-center gap-2">
                        <Save className="w-6 h-6" />
                        Job Preferences
                    </h2>

                    <div className="space-y-6">
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Target Roles (comma-separated)
                            </label>
                            <input
                                type="text"
                                value={preferences.target_roles.join(', ')}
                                onChange={(e) => handleArrayInput('target_roles', e.target.value)}
                                className="input-field"
                                placeholder="Software Engineer, Full Stack Developer"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Preferred Locations (comma-separated)
                            </label>
                            <input
                                type="text"
                                value={preferences.locations.join(', ')}
                                onChange={(e) => handleArrayInput('locations', e.target.value)}
                                className="input-field"
                                placeholder="San Francisco, New York, Remote"
                            />
                        </div>

                        <div className="flex items-center gap-3">
                            <input
                                type="checkbox"
                                id="remote_only"
                                checked={preferences.remote_only}
                                onChange={(e) => setPreferences({ ...preferences, remote_only: e.target.checked })}
                                className="w-5 h-5 text-primary-600 rounded"
                            />
                            <label htmlFor="remote_only" className="text-sm font-medium text-gray-700">
                                Remote positions only
                            </label>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Experience Level
                            </label>
                            <select
                                value={preferences.experience_level}
                                onChange={(e) => setPreferences({ ...preferences, experience_level: e.target.value })}
                                className="input-field"
                            >
                                <option value="">Any</option>
                                <option value="entry">Entry Level</option>
                                <option value="mid">Mid Level</option>
                                <option value="senior">Senior Level</option>
                                <option value="lead">Lead/Principal</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Minimum Salary (USD)
                            </label>
                            <input
                                type="number"
                                value={preferences.salary_min}
                                onChange={(e) => setPreferences({ ...preferences, salary_min: e.target.value })}
                                className="input-field"
                                placeholder="80000"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Keywords (comma-separated)
                            </label>
                            <input
                                type="text"
                                value={preferences.keywords.join(', ')}
                                onChange={(e) => handleArrayInput('keywords', e.target.value)}
                                className="input-field"
                                placeholder="React, Python, Machine Learning"
                            />
                        </div>

                        <button
                            onClick={handleSavePreferences}
                            disabled={saving}
                            className="btn-primary flex items-center gap-2"
                        >
                            <Save className="w-5 h-5" />
                            {saving ? 'Saving...' : 'Save Preferences'}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
