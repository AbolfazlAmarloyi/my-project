// src/AuthContext.jsx

import React, { createContext, useState, useEffect, useContext, useMemo, useCallback } from 'react';
import apiClient from './api';

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const response = await apiClient.get('/quran/profile/');
        setUser(response.data);
      } catch (error) {
        setUser(null);
      } finally {
        setLoading(false);
      }
    };
    fetchUser();
  }, []);

  const login = useCallback(async (username, password) => {
    const response = await apiClient.post('/auth/login/', { username, password });
    const userResponse = await apiClient.get('/quran/profile/');
    setUser(userResponse.data);
    return response;
  }, []);

  const register = useCallback(async (userData) => {
    return await apiClient.post('/auth/registration/', userData);
  }, []);

  const logout = useCallback(async () => {
    try {
      await apiClient.post('/auth/logout/');
    } catch (error) {
      console.error('Logout failed', error);
    } finally {
      setUser(null);
    }
  }, []);

  const value = useMemo(() => ({
    user,
    setUser,
    login,
    register,
    logout,
    isAuthenticated: !!user,
    loading,
  }), [user, loading, login, register, logout]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};