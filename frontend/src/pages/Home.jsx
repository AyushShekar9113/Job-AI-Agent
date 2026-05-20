import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Navbar from '../components/common/Navbar';
import { Briefcase, FileText, BarChart3, Upload, ArrowRight } from 'lucide-react';

export default function Home() {
    const { user } = useAuth();

    return (
        <div className="min-h-screen bg-gray-50">
            <Navbar />

            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                {/* Hero Section */}
                <div className="text-center mb-16">
                    <h1 className="text-5xl font-bold text-gray-900 mb-4">
                        Welcome back, <span className="gradient-text">{user?.full_name?.split(' ')[0]}</span>
                    </h1>
                    <p className="text-xl text-gray-600 max-w-2xl mx-auto">
                        Your AI-powered job search assistant is ready to help you find and apply to the perfect opportunities
                    </p>
                </div>

                {/* Quick Actions */}
                <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
                    <Link to="/jobs" className="card hover:scale-105 transition-transform duration-200">
                        <div className="flex items-center gap-4">
                            <div className="p-3 bg-primary-100 rounded-lg">
                                <Briefcase className="w-6 h-6 text-primary-600" />
                            </div>
                            <div>
                                <h3 className="font-semibold text-gray-900">Browse Jobs</h3>
                                <p className="text-sm text-gray-600">AI-ranked matches</p>
                            </div>
                        </div>
                    </Link>

                    <Link to="/applications" className="card hover:scale-105 transition-transform duration-200">
                        <div className="flex items-center gap-4">
                            <div className="p-3 bg-secondary-100 rounded-lg">
                                <FileText className="w-6 h-6 text-secondary-600" />
                            </div>
                            <div>
                                <h3 className="font-semibold text-gray-900">Applications</h3>
                                <p className="text-sm text-gray-600">Track progress</p>
                            </div>
                        </div>
                    </Link>

                    <Link to="/analytics" className="card hover:scale-105 transition-transform duration-200">
                        <div className="flex items-center gap-4">
                            <div className="p-3 bg-green-100 rounded-lg">
                                <BarChart3 className="w-6 h-6 text-green-600" />
                            </div>
                            <div>
                                <h3 className="font-semibold text-gray-900">Analytics</h3>
                                <p className="text-sm text-gray-600">View insights</p>
                            </div>
                        </div>
                    </Link>

                    <Link to="/settings" className="card hover:scale-105 transition-transform duration-200">
                        <div className="flex items-center gap-4">
                            <div className="p-3 bg-orange-100 rounded-lg">
                                <Upload className="w-6 h-6 text-orange-600" />
                            </div>
                            <div>
                                <h3 className="font-semibold text-gray-900">Upload Resume</h3>
                                <p className="text-sm text-gray-600">Update profile</p>
                            </div>
                        </div>
                    </Link>
                </div>

                {/* Features Grid */}
                <div className="grid md:grid-cols-3 gap-8">
                    <div className="card">
                        <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mb-4">
                            <Briefcase className="w-6 h-6 text-primary-600" />
                        </div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-2">Smart Job Matching</h3>
                        <p className="text-gray-600 mb-4">
                            Our AI analyzes your resume and ranks jobs by compatibility, showing you the best opportunities first.
                        </p>
                        <Link to="/jobs" className="text-primary-600 font-medium flex items-center gap-2 hover:gap-3 transition-all">
                            Explore Jobs <ArrowRight className="w-4 h-4" />
                        </Link>
                    </div>

                    <div className="card">
                        <div className="w-12 h-12 bg-secondary-100 rounded-lg flex items-center justify-center mb-4">
                            <FileText className="w-6 h-6 text-secondary-600" />
                        </div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-2">AI Cover Letters</h3>
                        <p className="text-gray-600 mb-4">
                            Generate personalized, professional cover letters tailored to each job in seconds.
                        </p>
                        <Link to="/applications" className="text-secondary-600 font-medium flex items-center gap-2 hover:gap-3 transition-all">
                            View Applications <ArrowRight className="w-4 h-4" />
                        </Link>
                    </div>

                    <div className="card">
                        <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mb-4">
                            <BarChart3 className="w-6 h-6 text-green-600" />
                        </div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-2">Weekly Insights</h3>
                        <p className="text-gray-600 mb-4">
                            Get AI-powered analytics on your job search progress and actionable recommendations.
                        </p>
                        <Link to="/analytics" className="text-green-600 font-medium flex items-center gap-2 hover:gap-3 transition-all">
                            See Analytics <ArrowRight className="w-4 h-4" />
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    );
}
