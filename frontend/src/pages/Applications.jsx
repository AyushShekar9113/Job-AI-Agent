import { useState, useEffect } from 'react';
import Navbar from '../components/common/Navbar';
import { applicationService } from '../services/auth';
import { FileText, Clock, CheckCircle, XCircle, Award } from 'lucide-react';

export default function Applications() {
    const [applications, setApplications] = useState([]);
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        try {
            const [appsData, statsData] = await Promise.all([
                applicationService.getAll(),
                applicationService.getStats()
            ]);
            setApplications(appsData);
            setStats(statsData);
        } catch (err) {
            console.error('Failed to fetch applications:', err);
        } finally {
            setLoading(false);
        }
    };

    const getStatusBadge = (status) => {
        const badges = {
            saved: { class: 'badge-info', icon: Clock },
            applied: { class: 'badge-warning', icon: FileText },
            interview: { class: 'badge-success', icon: Award },
            rejected: { class: 'badge-danger', icon: XCircle },
            offer: { class: 'badge-success', icon: CheckCircle }
        };
        const badge = badges[status] || badges.saved;
        const Icon = badge.icon;
        return (
            <span className={`badge ${badge.class} flex items-center gap-1`}>
                <Icon className="w-4 h-4" />
                {status.charAt(0).toUpperCase() + status.slice(1)}
            </span>
        );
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
                <h1 className="text-3xl font-bold text-gray-900 mb-8">My Applications</h1>

                {/* Stats Cards */}
                {stats && (
                    <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
                        <div className="card">
                            <p className="text-sm text-gray-600 mb-1">Total</p>
                            <p className="text-2xl font-bold text-gray-900">{stats.total}</p>
                        </div>
                        <div className="card">
                            <p className="text-sm text-gray-600 mb-1">Saved</p>
                            <p className="text-2xl font-bold text-blue-600">{stats.saved}</p>
                        </div>
                        <div className="card">
                            <p className="text-sm text-gray-600 mb-1">Applied</p>
                            <p className="text-2xl font-bold text-yellow-600">{stats.applied}</p>
                        </div>
                        <div className="card">
                            <p className="text-sm text-gray-600 mb-1">Interviews</p>
                            <p className="text-2xl font-bold text-green-600">{stats.interview}</p>
                        </div>
                        <div className="card">
                            <p className="text-sm text-gray-600 mb-1">Offers</p>
                            <p className="text-2xl font-bold text-purple-600">{stats.offer}</p>
                        </div>
                    </div>
                )}

                {/* Applications List */}
                <div className="space-y-4">
                    {applications.map((app) => (
                        <div key={app.id} className="card">
                            <div className="flex justify-between items-start mb-4">
                                <div className="flex-1">
                                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                                        Job ID: {app.job_id}
                                    </h3>
                                    <div className="flex items-center gap-3 mb-3">
                                        {getStatusBadge(app.status)}
                                        {app.match_score && (
                                            <span className="text-sm text-gray-600">
                                                Match Score: <strong>{app.match_score}%</strong>
                                            </span>
                                        )}
                                    </div>
                                    {app.match_explanation && (
                                        <p className="text-sm text-gray-600 mb-3">{app.match_explanation}</p>
                                    )}
                                    {app.notes && (
                                        <div className="bg-gray-50 rounded-lg p-3">
                                            <p className="text-sm text-gray-700">{app.notes}</p>
                                        </div>
                                    )}
                                </div>
                            </div>
                            <div className="text-sm text-gray-500">
                                Updated: {new Date(app.updated_at).toLocaleDateString()}
                            </div>
                        </div>
                    ))}

                    {applications.length === 0 && (
                        <div className="text-center py-12">
                            <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                            <h3 className="text-lg font-medium text-gray-900 mb-2">No applications yet</h3>
                            <p className="text-gray-600">Start by browsing and saving jobs</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
