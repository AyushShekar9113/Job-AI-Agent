import { useState, useEffect } from 'react';
import Navbar from '../components/common/Navbar';
import { analyticsService } from '../services/auth';
import { TrendingUp, Target, Lightbulb } from 'lucide-react';

export default function Analytics() {
    const [analytics, setAnalytics] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchAnalytics();
    }, []);

    const fetchAnalytics = async () => {
        try {
            const data = await analyticsService.getWeekly(4);
            setAnalytics(data);
        } catch (err) {
            console.error('Failed to fetch analytics:', err);
        } finally {
            setLoading(false);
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

    const latestAnalytics = analytics[0];

    return (
        <div className="min-h-screen bg-gray-50">
            <Navbar />

            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                <h1 className="text-3xl font-bold text-gray-900 mb-8">Analytics & Insights</h1>

                {latestAnalytics ? (
                    <>
                        {/* Weekly Metrics */}
                        <div className="grid md:grid-cols-4 gap-6 mb-8">
                            <div className="card">
                                <div className="flex items-center gap-3 mb-2">
                                    <div className="p-2 bg-blue-100 rounded-lg">
                                        <Target className="w-5 h-5 text-blue-600" />
                                    </div>
                                    <p className="text-sm text-gray-600">Jobs Discovered</p>
                                </div>
                                <p className="text-3xl font-bold text-gray-900">{latestAnalytics.metrics.jobs_discovered}</p>
                            </div>

                            <div className="card">
                                <div className="flex items-center gap-3 mb-2">
                                    <div className="p-2 bg-green-100 rounded-lg">
                                        <TrendingUp className="w-5 h-5 text-green-600" />
                                    </div>
                                    <p className="text-sm text-gray-600">Applications Sent</p>
                                </div>
                                <p className="text-3xl font-bold text-gray-900">{latestAnalytics.metrics.applications_sent}</p>
                            </div>

                            <div className="card">
                                <div className="flex items-center gap-3 mb-2">
                                    <div className="p-2 bg-purple-100 rounded-lg">
                                        <Lightbulb className="w-5 h-5 text-purple-600" />
                                    </div>
                                    <p className="text-sm text-gray-600">Interviews</p>
                                </div>
                                <p className="text-3xl font-bold text-gray-900">{latestAnalytics.metrics.interviews_scheduled}</p>
                            </div>

                            <div className="card">
                                <div className="flex items-center gap-3 mb-2">
                                    <div className="p-2 bg-orange-100 rounded-lg">
                                        <Target className="w-5 h-5 text-orange-600" />
                                    </div>
                                    <p className="text-sm text-gray-600">Avg Match Score</p>
                                </div>
                                <p className="text-3xl font-bold text-gray-900">{latestAnalytics.metrics.avg_match_score}%</p>
                            </div>
                        </div>

                        {/* AI Insights */}
                        <div className="card mb-8">
                            <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center gap-2">
                                <Lightbulb className="w-6 h-6 text-yellow-600" />
                                AI-Generated Insights
                            </h2>
                            <div className="prose max-w-none">
                                <p className="text-gray-700 whitespace-pre-line">{latestAnalytics.insights}</p>
                            </div>
                        </div>

                        {/* Top Skills */}
                        {latestAnalytics.metrics.top_skills_matched.length > 0 && (
                            <div className="card">
                                <h2 className="text-xl font-semibold text-gray-900 mb-4">Top Matched Skills</h2>
                                <div className="flex flex-wrap gap-2">
                                    {latestAnalytics.metrics.top_skills_matched.map((skill, index) => (
                                        <span key={index} className="badge badge-success">
                                            {skill}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        )}
                    </>
                ) : (
                    <div className="text-center py-12">
                        <TrendingUp className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                        <h3 className="text-lg font-medium text-gray-900 mb-2">No analytics available yet</h3>
                        <p className="text-gray-600">Start applying to jobs to see your insights</p>
                    </div>
                )}
            </div>
        </div>
    );
}
