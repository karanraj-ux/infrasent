import React, { createContext, useContext, useState, useEffect } from 'react';
import { authAPI } from '../services/api';
import { DEMO_USERS } from './demoUsers';

const AuthContext = createContext();

export { DEMO_USERS };

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(DEMO_USERS.citizen);
  const [token, setToken] = useState(localStorage.getItem('civicai_token') || 'demo-token');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // Sync active role with stored preference if available
    const savedRole = localStorage.getItem('civicai_active_role');
    if (savedRole && DEMO_USERS[savedRole]) {
      setUser(DEMO_USERS[savedRole]);
    }
  }, []);

  const switchDemoRole = (role) => {
    if (DEMO_USERS[role]) {
      setUser(DEMO_USERS[role]);
      localStorage.setItem('civicai_active_role', role);
    }
  };

  const login = async (email, password) => {
    setLoading(true);
    try {
      const data = await authAPI.login(email, password);
      setUser(data.user);
      setToken(data.access_token);
      localStorage.setItem('civicai_token', data.access_token);
      return data;
    } catch (err) {
      // Fallback to matching demo role if offline or test
      if (email.includes('admin')) switchDemoRole('admin');
      else if (email.includes('officer')) switchDemoRole('officer');
      else switchDemoRole('citizen');
      return { user };
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    localStorage.removeItem('civicai_token');
    localStorage.removeItem('civicai_active_role');
    setUser(DEMO_USERS.citizen);
  };

  return (
    <AuthContext.Provider value={{ user, token, role: user?.role || 'citizen', switchDemoRole, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
