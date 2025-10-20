// src/components/LoginPage.jsx

import React, { useState, useEffect } from 'react';
import { useNavigate, Link, useLocation, Navigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';

const LoginPage = () => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const { login, isAuthenticated, loading } = useAuth(); // isAuthenticated و loading را از context می‌گیریم
    const navigate = useNavigate();
    const location = useLocation();

    const message = location.state?.message;

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        try {
            await login(username, password);
            navigate('/'); // پس از لاگین موفق، به صفحه اصلی برو
        } catch (err) {
            console.error('Login error:', err);
            if (err.response && (err.response.status === 401 || err.response.status === 400)) {
                setError('نام کاربری یا رمز عبور اشتباه است.');
            } else {
                setError('خطایی در ارتباط با سرور رخ داد. لطفاً دوباره تلاش کنید.');
            }
        }
    };

    // --- منطق جدید برای Redirect ---
    // اگر در حال بررسی وضعیت لاگین هستیم، چیزی نمایش نده
    if (loading) {
        return <div className="loading-spinner">درحال بررسی وضعیت...</div>;
    }

    // اگر کاربر لاگین کرده است، او را به صفحه پروفایل هدایت کن
    if (isAuthenticated) {
        return <Navigate to="/profile" replace />;
    }
    // --------------------------------

    // اگر کاربر لاگین نکرده، فرم ورود را نمایش بده
    return (
        <div className="auth-container">
            <div className="auth-card">
                <h2>ورود به حساب کاربری</h2>
                <form onSubmit={handleSubmit}>
                    {message && <p className="success-message">{message}</p>}
                    {error && <p className="error-message">{error}</p>}
                    <div className="form-group">
                        <label htmlFor="username">نام کاربری یا ایمیل</label>
                        <input
                            type="text"
                            id="username"
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            required
                        />
                    </div>
                    <div className="form-group">
                        <label htmlFor="password">رمز عبور</label>
                        <input
                            type="password"
                            id="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>
                    <button type="submit" className="submit-btn">ورود</button>
                </form>
                <div className="form-footer">
                    <p>حساب کاربری ندارید؟ <Link to="/register">ثبت‌نام کنید</Link></p>
                </div>
            </div>
        </div>
    );
};

export default LoginPage;