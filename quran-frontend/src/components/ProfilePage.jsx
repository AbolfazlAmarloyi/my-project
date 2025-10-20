// src/components/ProfilePage.jsx

import React from 'react';
import { useAuth } from '../AuthContext';
import { Link } from 'react-router-dom';

// هیچ فایل CSS اختصاصی وارد نشده است

const ProfilePage = () => {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="loading-spinner">درحال بارگذاری اطلاعات...</div>;
  }

  if (!user) {
    return (
      <div className="page-container">
        <h2>صفحه پروفایل</h2>
        <p>برای مشاهده این صفحه، لطفاً ابتدا وارد حساب کاربری خود شوید.</p>
        <Link to="/login" className="submit-btn">رفتن به صفحه ورود</Link>
      </div>
    );
  }

  // از کلاس‌های عمومی مانند page-container و card استفاده می‌کنیم
  return (
    <div className="page-container">
      <div className="profile-header card">
        <i className="bi bi-person-circle profile-icon"></i>
        <div className="profile-info">
          <h2>{user.first_name || user.last_name ? `${user.first_name} ${user.last_name}` : user.username}</h2>
          <p className="role-badge">{user.role === 'student' ? 'قرآن آموز' : 'استاد'}</p>
          <p className="email-info">{user.email}</p>
        </div>
      </div>

      <div className="profile-section card">
        <h3><i className="bi bi-collection-fill"></i> دوره‌های ثبت نام شده</h3>
        {user.course_registrations && user.course_registrations.length > 0 ? (
          <ul className="profile-list">
            {user.course_registrations.map(reg => (
              <li key={reg.id} className="profile-list-item">
                <Link to={`/course/${reg.course.id}`}>
                  <strong>{reg.course.title}</strong>
                  {/* Note: instructor_name needs to be added to the serializer in backend */}
                  <span>استاد: {reg.course.instructor_name || 'نامشخص'}</span>
                  <span className="date-info">تاریخ ثبت نام: {new Date(reg.registration_date).toLocaleDateString('fa-IR')}</span>
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <p>شما هنوز در هیچ دوره‌ای ثبت‌نام نکرده‌اید.</p>
        )}
      </div>

      <div className="profile-section card">
        <h3><i className="bi bi-trophy-fill"></i> نتایج مسابقات من</h3>
        {user.competition_results && user.competition_results.length > 0 ? (
          <ul className="profile-list">
            {user.competition_results.map(result => (
              <li key={result.competition} className="profile-list-item result-item">
                <strong>{result.competition}</strong>
                <span className="score-badge">نمره: {result.score} از {result.total_questions}</span>
                <span className="date-info">تاریخ شرکت: {new Date(result.completed_at).toLocaleDateString('fa-IR')}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p>شما هنوز در هیچ مسابقه‌ای شرکت نکرده‌اید.</p>
        )}
      </div>
    </div>
  );
};

export default ProfilePage;