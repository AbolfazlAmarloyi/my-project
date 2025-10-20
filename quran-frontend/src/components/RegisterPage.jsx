// src/components/RegisterPage.jsx

import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import apiClient from '../api';

const RegisterPage = () => {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [password2, setPassword2] = useState('');
  const [errors, setErrors] = useState({});
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});

    if (password !== password2) {
      setErrors({ non_field_errors: ['رمزهای عبور با یکدیگر مطابقت ندارند.'] });
      return;
    }

    setIsLoading(true);

    try {
      // درخواست را با فیلدهای 'password1' و 'password2' ارسال می‌کنیم
      await apiClient.post('/auth/registration/', {
        username,
        email,
        password1: password,
        password2: password2,
      });

      navigate('/login', { state: { message: 'ثبت نام شما با موفقیت انجام شد. اکنون می‌توانید وارد شوید.' } });

    } catch (err) {
      if (err.response && err.response.data) {
        console.error("خطاهای ولیدیشن از سرور:", err.response.data);
        setErrors(err.response.data);
      } else {
        setErrors({ non_field_errors: ['خطایی در ارتباط با سرور رخ داد.'] });
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <form className="auth-card" onSubmit={handleSubmit}>
        <h2>ایجاد حساب کاربری</h2>

        {errors.non_field_errors && (
            <div className="error-message">{errors.non_field_errors[0]}</div>
        )}

        <div className="form-group">
          <label htmlFor="username">نام کاربری</label>
          <input type="text" id="username" value={username} onChange={(e) => setUsername(e.target.value)} required disabled={isLoading} />
          {errors.username && <p className="field-error">{errors.username[0]}</p>}
        </div>

        <div className="form-group">
          <label htmlFor="email">ایمیل</label>
          <input type="email" id="email" value={email} onChange={(e) => setEmail(e.target.value)} required disabled={isLoading} />
          {errors.email && <p className="field-error">{errors.email[0]}</p>}
        </div>

        <div className="form-group">
          <label htmlFor="password">رمز عبور</label>
          <input type="password" id="password" value={password} onChange={(e) => setPassword(e.target.value)} required disabled={isLoading} />
          {/* خطا را برای فیلد 'password1' نمایش می‌دهیم */}
          {errors.password1 && <p className="field-error">{errors.password1[0]}</p>}
        </div>

        <div className="form-group">
          <label htmlFor="password2">تکرار رمز عبور</label>
          <input type="password" id="password2" value={password2} onChange={(e) => setPassword2(e.target.value)} required disabled={isLoading} />
          {errors.password2 && <p className="field-error">{errors.password2[0]}</p>}
        </div>

        <button type="submit" className="submit-btn" disabled={isLoading}>
          {isLoading ? 'در حال ثبت نام...' : 'ثبت نام'}
        </button>

        <div className="form-footer">
          <p>قبلاً ثبت نام کرده‌اید؟ <Link to="/login">وارد شوید</Link></p>
        </div>
      </form>
    </div>
  );
};

export default RegisterPage;