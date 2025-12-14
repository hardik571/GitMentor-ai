import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { supabase } from '../supabaseClient';
import { LayoutDashboard, LogOut, Github, ChevronRight, CheckCircle, AlertCircle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export default function Dashboard() {
    const [repoUrl, setRepoUrl] = useState('');
    const [loading, setLoading] = useState(false);
    const [analysisResult, setAnalysisResult] = useState(null);
    const [error, setError] = useState(null);
    const [history, setHistory] = useState([]);
    const navigate = useNavigate();

    useEffect(() => {
        fetchHistory();
    }, []);

    const fetchHistory = async () => {
        const { data: { user } } = await supabase.auth.getUser();
        if (user) {
            const { data, error } = await supabase
                .from('analysis_history')
                .select('*')
                .eq('user_id', user.id)
                .order('created_at', { ascending: false });

            if (!error) setHistory(data);
        }
    };

    const handleLogout = async () => {
        await supabase.auth.signOut();
        navigate('/auth');
    };

    const handleAnalyze = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError(null);
        setAnalysisResult(null);

        try {
            // Get current session for token
            const { data: { session } } = await supabase.auth.getSession();
            const token = session?.access_token;

            const response = await axios.post('http://localhost:8000/analyze', {
                repo_url: repoUrl
            }, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });

            setAnalysisResult(response.data);
            fetchHistory(); // Refresh history

        } catch (err) {
            setError(err.response?.data?.detail || 'Analysis failed. Please check the URL and try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Navbar */}
            <nav className="bg-white shadow-sm border-b border-gray-200 px-6 py-4 flex justify-between items-center">
                <div className="flex items-center space-x-2">
                    <LayoutDashboard className="w-6 h-6 text-blue-600" />
                    <span className="text-xl font-bold text-gray-800">GitMentor AI</span>
                </div>
                <button
                    onClick={handleLogout}
                    className="flex items-center text-gray-600 hover:text-red-500 transition-colors"
                >
                    <LogOut className="w-5 h-5 mr-2" />
                    Logout
                </button>
            </nav>

            <div className="max-w-7xl mx-auto px-6 py-8 grid grid-cols-1 lg:grid-cols-3 gap-8">

                {/* Main Content Area */}
                <div className="lg:col-span-2 space-y-8">

                    {/* Input Section */}
                    <div className="bg-white p-8 rounded-xl shadow-sm border border-gray-100">
                        <h1 className="text-3xl font-bold text-gray-900 mb-2">Analyze Your Codebase</h1>
                        <p className="text-gray-500 mb-6">Get an AI-powered evaluation of your project structure, quality, and roadmap.</p>

                        <form onSubmit={handleAnalyze} className="relative">
                            <div className="flex items-center shadow-sm rounded-lg overflow-hidden border border-gray-300 focus-within:ring-2 focus-within:ring-blue-500">
                                <div className="pl-4 pr-3 text-gray-400">
                                    <Github className="w-6 h-6" />
                                </div>
                                <input
                                    type="url"
                                    value={repoUrl}
                                    onChange={(e) => setRepoUrl(e.target.value)}
                                    placeholder="https://github.com/username/repo"
                                    required
                                    className="w-full py-4 outline-none text-gray-700 bg-transparent"
                                />
                                <button
                                    type="submit"
                                    disabled={loading}
                                    className="bg-blue-600 text-white px-8 py-4 font-semibold hover:bg-blue-700 transition disabled:bg-blue-300"
                                >
                                    {loading ? 'Analyzing...' : 'Analyze'}
                                </button>
                            </div>
                        </form>

                        {error && (
                            <div className="mt-4 p-4 flex items-center bg-red-50 text-red-700 border border-red-200 rounded-lg">
                                <AlertCircle className="w-5 h-5 mr-2" />
                                {error}
                            </div>
                        )}
                    </div>

                    {/* Results Section */}
                    {analysisResult && (
                        <div className="space-y-6 animate-fade-in-up">

                            {/* Score & Summary Card */}
                            <div className="bg-white p-8 rounded-xl shadow-sm border border-gray-100 grid md:grid-cols-3 gap-6">
                                <div className="flex flex-col items-center justify-center p-6 bg-blue-50 rounded-2xl border border-blue-100">
                                    <span className="text-sm font-semibold text-blue-600 uppercase tracking-wider mb-2">Code Score</span>
                                    <div className="text-6xl font-black text-gray-900">{analysisResult.score}<span className="text-4xl text-gray-400 font-medium">/100</span></div>
                                </div>
                                <div className="md:col-span-2 flex flex-col justify-center">
                                    <h3 className="text-lg font-bold text-gray-900 mb-3">Executive Summary</h3>
                                    <p className="text-gray-600 text-lg leading-relaxed">"{analysisResult.summary}"</p>
                                </div>
                            </div>

                            {/* Roadmap Card */}
                            <div className="bg-white p-8 rounded-xl shadow-sm border border-gray-100">
                                <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center">
                                    <CheckCircle className="w-6 h-6 text-green-500 mr-2" />
                                    Your Personalized Roadmap
                                </h3>
                                <div className="space-y-4">
                                    {analysisResult.roadmap.map((step, idx) => (
                                        <div key={idx} className="flex items-start p-4 hover:bg-gray-50 rounded-lg transition-colors border-l-4 border-blue-500 bg-white shadow-sm">
                                            <div className="flex-shrink-0 w-8 h-8 flex items-center justify-center bg-blue-100 text-blue-600 font-bold rounded-full mr-4">
                                                {idx + 1}
                                            </div>
                                            <p className="text-gray-700 font-medium pt-1">{step}</p>
                                        </div>
                                    ))}
                                </div>
                            </div>

                        </div>
                    )}

                </div>

                {/* Sidebar History */}
                <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 h-fit">
                    <h3 className="text-lg font-bold text-gray-900 mb-4">Past Analysis</h3>
                    {history.length === 0 ? (
                        <p className="text-gray-400 text-sm">No history yet.</p>
                    ) : (
                        <div className="space-y-3">
                            {history.map((item) => (
                                <div key={item.id} className="p-3 border rounded-lg hover:shadow-md transition-shadow">
                                    <div className="flex justify-between items-center mb-1">
                                        <span className={`px-2 py-0.5 text-xs font-bold rounded ${item.score >= 80 ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'}`}>
                                            Score: {item.score}
                                        </span>
                                        <span className="text-xs text-gray-400">{new Date(item.created_at).toLocaleDateString()}</span>
                                    </div>
                                    <p className="text-sm text-gray-600 truncate font-medium">
                                        {item.repo_url.replace('https://github.com/', '')}
                                    </p>
                                </div>
                            ))}
                        </div>
                    )}
                </div>

            </div>
        </div>
    );
}
