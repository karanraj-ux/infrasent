import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import { ErrorBoundary } from './components/ErrorBoundary';
import { Navbar } from './components/Navbar';
import { CitizenDashboard } from './pages/CitizenDashboard';
import { OfficerDashboard } from './pages/OfficerDashboard';
import { AdminDashboard } from './pages/AdminDashboard';
import { ComplaintDetailPage } from './pages/ComplaintDetailPage';
import { NotificationsPage } from './pages/NotificationsPage';
import { ClosureAuditPage } from './pages/ClosureAuditPage';

const RootRedirect = () => {
  const { role } = useAuth();
  if (role === 'admin') return <Navigate to="/admin" replace />;
  if (role === 'officer') return <Navigate to="/officer" replace />;
  return <Navigate to="/citizen" replace />;
};

function App() {
  return (
    <ErrorBoundary>
      <ThemeProvider>
        <AuthProvider>
          <BrowserRouter>
            <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex flex-col font-sans selection:bg-brand-500 selection:text-white transition-colors duration-200">
              <Navbar />
              <main className="flex-1">
                <Routes>
                  <Route path="/" element={<RootRedirect />} />
                  <Route path="/citizen" element={<CitizenDashboard />} />
                  <Route path="/officer" element={<OfficerDashboard />} />
                  <Route path="/admin" element={<AdminDashboard />} />
                  <Route path="/audit" element={<ClosureAuditPage />} />
                  <Route path="/complaints/:id" element={<ComplaintDetailPage />} />
                  <Route path="/notifications" element={<NotificationsPage />} />
                  <Route path="*" element={<Navigate to="/" replace />} />
                </Routes>
              </main>
            </div>
          </BrowserRouter>
        </AuthProvider>
      </ThemeProvider>
    </ErrorBoundary>
  );
}

export default App;
