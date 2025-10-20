// src/api.js

import axios from 'axios';

// --- تغییر اصلی در این خط است ---
const API_URL = 'https://127.0.0.1:8000/api/v1'; // <-- http به https تغییر کرد
const apiClient = axios.create({
  baseURL: API_URL,
  withCredentials: true, // این گزینه برای ارسال و دریافت کوکی‌ها ضروری است
  headers: {
    'Content-Type': 'application/json',
  },
});

// اضافه کردن Interceptor برای مدیریت خطاهای احراز هویت
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // اگر کاربر احراز هویت نشده بود، می‌توان او را به صفحه لاگین هدایت کرد
      // window.location.href = '/login';
      console.error('Unauthorized access - redirecting to login');
    }
    return Promise.reject(error);
  }
);

export default apiClient;