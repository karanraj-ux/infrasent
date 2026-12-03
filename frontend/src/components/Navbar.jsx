import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { DEMO_USERS } from '../context/demoUsers';
import { useTheme } from '../context/ThemeContext';
import { notificationsAPI } from '../services/api';
import { 
  Building2, 
  Sun, 
  Moon, 
  Bell, 
  ShieldCheck, 
  User, 
  ChevronDown, 
  CheckCircle2, 
  Sparkles,
  MapPin,
  FileText,
  Award
} from 'lucide-react';

export const Navbar = () => {
  const { user, role, switchDemoRole } = useAuth();
  const { darkMode, toggleDarkMode } = useTheme();
  const navigate = useNavigate();
  const [unreadCount, setUnreadCount] = useState(3);
  const [isRoleMenuOpen, setIsRoleMenuOpen] = useState(false);

  useEffect(() => {
    notificationsAPI.list()
      .then(notifs => {
        const unread = notifs.filter(n => !n.is_read).length;
        setUnreadCount(unread || 2);
      })
      .catch(() => setUnreadCount(2));
  }, [role]);

  const handleRoleSelect = (r) => {
    switchDemoRole(r);
    setIsRoleMenuOpen(false);
    if (r === 'admin') navigate('/admin');
    else if (r === 'officer') navigate('/officer');
    else navigate('/citizen');
  };

  return (
    <header className="sticky top-0 z-50 backdrop-blur-md bg-white/80 dark:bg-slate-900/80 border-b border-slate-200 dark:border-slate-800 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        
        {/* Brand */}
        <div className="flex items-center space-x-3">
          <Link to="/" className="flex items-center space-x-2.5 group">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-600 to-indigo-500 flex items-center justify-center text-white shadow-lg shadow-brand-500/25 group-hover:scale-105 transition-transform">
              <Building2 className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center space-x-1.5">
                <span className="font-bold text-lg tracking-tight bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
                  InfraSent
                </span>
                <span className="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-semibold bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
                  <Sparkles className="w-2.5 h-2.5 mr-0.5" /> AI Agent
                </span>
              </div>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 font-medium hidden sm:block">
                Smart Mobility & Road Infrastructure Audit
              </p>
            </div>
          </Link>
        </div>

        {/* Center Navigation Links based on active role */}
        <nav className="hidden md:flex items-center space-x-1 text-sm font-medium">
          <Link 
            to="/citizen" 
            className={`px-3 py-1.5 rounded-lg transition-colors ${role === 'citizen' ? 'text-brand-600 dark:text-brand-400 bg-brand-50 dark:bg-brand-950/40' : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800'}`}
          >
            Citizen Portal
          </Link>
          <Link 
            to="/officer" 
            className={`px-3 py-1.5 rounded-lg transition-colors ${role === 'officer' ? 'text-brand-600 dark:text-brand-400 bg-brand-50 dark:bg-brand-950/40' : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800'}`}
          >
            Officer Field Desk
          </Link>
          <Link 
            to="/admin" 
            className={`px-3 py-1.5 rounded-lg transition-colors ${role === 'admin' ? 'text-brand-600 dark:text-brand-400 bg-brand-50 dark:bg-brand-950/40' : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800'}`}
          >
            Admin Analytics & Map
          </Link>
          <Link 
            to="/audit" 
            className="px-3 py-1.5 rounded-lg transition-colors text-emerald-600 dark:text-emerald-400 bg-emerald-50/60 dark:bg-emerald-950/40 border border-emerald-500/30 flex items-center space-x-1.5 font-bold hover:bg-emerald-100 dark:hover:bg-emerald-900/40"
          >
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-500" />
            <span>Closure Audit (CV)</span>
          </Link>
        </nav>

        {/* Right Controls */}
        <div className="flex items-center space-x-3">
          {/* Citizen Civic Karma Pill */}
          {role === 'citizen' && (
            <div className="hidden sm:flex items-center space-x-1 px-2.5 py-1 rounded-full bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 text-[11px] font-bold text-amber-700 dark:text-amber-300">
              <Award className="w-3.5 h-3.5 text-amber-500" />
              <span>{user?.civic_credits || 180} Karma</span>
            </div>
          )}

          {/* Role Switcher Pill */}
          <div className="relative">
            <button
              onClick={() => setIsRoleMenuOpen(!isRoleMenuOpen)}
              className="flex items-center space-x-2 px-3 py-1.5 text-xs font-semibold rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors"
            >
              <ShieldCheck className="w-3.5 h-3.5 text-brand-500" />
              <span className="capitalize">{role} Mode</span>
              <ChevronDown className="w-3 h-3 text-slate-400" />
            </button>

            {isRoleMenuOpen && (
              <div className="absolute right-0 mt-2 w-56 rounded-xl bg-white dark:bg-slate-800 shadow-xl border border-slate-200 dark:border-slate-700 py-1.5 z-50">
                <div className="px-3 py-1.5 border-b border-slate-100 dark:border-slate-700">
                  <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Switch Persona Role</p>
                </div>
                {['citizen', 'officer', 'admin'].map((r) => (
                  <button
                    key={r}
                    onClick={() => handleRoleSelect(r)}
                    className={`w-full text-left px-3 py-2 text-xs flex items-center justify-between hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors ${role === r ? 'text-brand-600 dark:text-brand-400 font-semibold bg-brand-50/50 dark:bg-brand-900/20' : 'text-slate-700 dark:text-slate-200'}`}
                  >
                    <div>
                      <p className="capitalize font-medium">{r}</p>
                      <p className="text-[10px] text-slate-400">{DEMO_USERS?.[r]?.full_name || r}</p>
                    </div>
                    {role === r && <CheckCircle2 className="w-3.5 h-3.5 text-brand-500" />}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Notifications Button */}
          <Link
            to="/notifications"
            className="relative p-2 rounded-lg text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            title="Notifications"
          >
            <Bell className="w-4 h-4" />
            {unreadCount > 0 && (
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-rose-500 animate-ping" />
            )}
            {unreadCount > 0 && (
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-rose-500" />
            )}
          </Link>

          {/* Dark Mode Toggle */}
          <button
            onClick={toggleDarkMode}
            className="p-2 rounded-lg text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            title={darkMode ? "Switch to Light Mode" : "Switch to Dark Mode"}
          >
            {darkMode ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-600" />}
          </button>

          {/* User Avatar */}
          <div className="flex items-center space-x-2 pl-2 border-l border-slate-200 dark:border-slate-800">
            <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-brand-600 to-indigo-600 flex items-center justify-center text-white text-xs font-bold uppercase shadow-sm">
              {user?.full_name?.charAt(0) || 'U'}
            </div>
            <div className="hidden lg:block text-left">
              <p className="text-xs font-semibold leading-none text-slate-900 dark:text-white">
                {user?.full_name?.split(' ')[0]}
              </p>
              <p className="text-[10px] text-slate-500 dark:text-slate-400 capitalize">
                {role}
              </p>
            </div>
          </div>

        </div>
      </div>
    </header>
  );
};
