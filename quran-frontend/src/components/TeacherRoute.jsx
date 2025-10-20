// src/components/TeacherRoute.jsx

import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';

// این کامپوننت حالا به عنوان یک Wrapper عمل می‌کند
const TeacherRoute = ({ children }) => {
  const auth = useAuth();

  if (auth.loading) {
    return <div className="loading-container">در حال بررسی دسترسی...</div>;
  }

  // اگر کاربر معلم بود، کامپوننت فرزند را نمایش بده
  if (auth.user && auth.user.role === 'teacher') {
    return children;
  }

  // در غیر این صورت، به صفحه اصلی هدایت کن
  return <Navigate to="/" replace />;
};

export default TeacherRoute;