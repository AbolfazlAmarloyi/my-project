// src/components/DashboardPage.jsx

import React, { useState, useEffect } from 'react';
import apiClient from '../api';
import { useAuth } from '../AuthContext';
import { Link } from 'react-router-dom';
import './Dashboard.css';

const DashboardPage = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const response = await apiClient.get('/dashboard/');
        setDashboardData(response.data);
      } catch (error) {
        console.error('Failed to fetch dashboard data', error);
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  if (loading) {
    return <p>در حال بارگذاری اطلاعات داشبورد...</p>;
  }

  if (!dashboardData) {
    return <p>اطلاعاتی برای نمایش وجود ندارد.</p>;
  }

  // Dashboard for Students
  const renderStudentDashboard = () => (
    <div className="dashboard-grid">
      <div className="dashboard-card">
        <h3>تکالیف پیش رو</h3>
        {dashboardData.upcoming_homeworks?.length > 0 ? (
          <ul>
            {dashboardData.upcoming_homeworks.map(hw => (
              <li key={hw.id}>
                <strong>{hw.title}</strong> - <span>مهلت: {new Date(hw.due_date).toLocaleDateString('fa-IR')}</span>
              </li>
            ))}
          </ul>
        ) : <p>تکلیف جدیدی ندارید.</p>}
      </div>
      <div className="dashboard-card">
        <h3>آخرین نمرات</h3>
        {dashboardData.recent_grades?.length > 0 ? (
          <ul>
            {dashboardData.recent_grades.map(sub => (
              <li key={sub.id}>
                <strong>{sub.homework_title}</strong>: <span>نمره: {sub.grade}</span>
              </li>
            ))}
          </ul>
        ) : <p>هنوز نمره‌ای برای شما ثبت نشده است.</p>}
      </div>
      <div className="dashboard-card full-width">
        <h3>اعلانات خوانده نشده</h3>
        {dashboardData.unread_notifications?.length > 0 ? (
          <ul>
            {dashboardData.unread_notifications.map(notif => (
              <li key={notif.id}>{notif.message}</li>
            ))}
          </ul>
        ) : <p>اعلان جدیدی ندارید.</p>}
      </div>
    </div>
  );

  // Dashboard for Teachers
  const renderTeacherDashboard = () => (
    <div className="dashboard-grid">
      <div className="dashboard-card">
        <h3>پاسخ‌های نیازمند بررسی</h3>
        {dashboardData.pending_submissions?.length > 0 ? (
          <ul>
            {dashboardData.pending_submissions.map(sub => (
              <li key={sub.id}>
                <Link to={`/teacher/homework/${sub.homework_id}`}>
                  <strong>{sub.student_name}</strong> برای تکلیف "{sub.homework_title}" پاسخی ارسال کرده است.
                </Link>
              </li>
            ))}
          </ul>
        ) : <p>پاسخ جدیدی برای بررسی وجود ندارد.</p>}
      </div>
      <div className="dashboard-card">
        <h3>جلسات امروز</h3>
        {dashboardData.todays_sessions?.length > 0 ? (
          <ul>
            {dashboardData.todays_sessions.map(session => (
              <li key={session.id}>
                <strong>{session.title}</strong> - دوره: {session.course_title} - <span>ساعت: {new Date(session.session_date).toLocaleTimeString('fa-IR')}</span>
              </li>
            ))}
          </ul>
        ) : <p>امروز جلسه‌ای برای شما ثبت نشده است.</p>}
      </div>
    </div>
  );

  return (
    <div className="dashboard-container">
      <h2>داشبورد {user.role === 'teacher' ? 'استاد' : 'قرآن‌آموز'}</h2>
      {user.role === 'teacher' ? renderTeacherDashboard() : renderStudentDashboard()}
    </div>
  );
};

export default DashboardPage;