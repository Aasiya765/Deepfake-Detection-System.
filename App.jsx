// src/App.jsx
import React, { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import Footer from './components/Footer';

// Pages
import Dashboard from './pages/Dashboard';
import Upload from './pages/Upload';
import History from './pages/History';
import Analytics from './pages/Analytics';
import Settings from './pages/Settings';
import Documentation from './pages/Documentation';

// Store
import { useAppStore } from './store/appStore';

// CSS
import './App.css';

export default function App() {
  const { isDarkMode, sidebarOpen } = useAppStore();

  useEffect(() => {
    // Set dark mode class on body
    if (isDarkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [isDarkMode]);

  return (
    <Router>
      <div className={`min-h-screen flex flex-col ${isDarkMode ? 'dark bg-slate-950' : 'bg-slate-50'}`}>
        {/* Toast notifications */}
        <Toaster position="top-right" />

        {/* Navbar */}
        <Navbar />

        {/* Main content */}
        <div className="flex flex-1 overflow-hidden">
          {/* Sidebar */}
          <Sidebar />

          {/* Main area */}
          <main
            className={`flex-1 overflow-auto transition-all duration-300 ${
              sidebarOpen ? 'ml-0' : 'ml-0'
            } ${isDarkMode ? 'bg-slate-950 text-white' : 'bg-slate-50 text-slate-900'}`}
          >
            <div className="p-4 lg:p-8">
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/upload" element={<Upload />} />
                <Route path="/history" element={<History />} />
                <Route path="/analytics" element={<Analytics />} />
                <Route path="/settings" element={<Settings />} />
                <Route path="/docs" element={<Documentation />} />
              </Routes>
            </div>
          </main>
        </div>

        {/* Footer */}
        <Footer />
      </div>
    </Router>
  );
}
