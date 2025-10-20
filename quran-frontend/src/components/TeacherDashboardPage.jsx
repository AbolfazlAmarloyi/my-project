// src/components/TeacherDashboardPage.jsx

import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import apiClient from '../api';

const fetchTeacherCourses = async () => {
  // ۱. اطمینان از صحت آدرس API
  const { data } = await apiClient.get('/quran/teacher/courses/');
  // ۲. اطمینان از بازگرداندن یک آرایه
  return data.results || data || []; // اگر هیچ‌کدام نبود، یک آرایه خالی برگردان
};

const TeacherDashboardPage = () => {
  const { data: courses, isLoading, isError, error } = useQuery({
    queryKey: ['teacherCourses'],
    queryFn: fetchTeacherCourses,
  });

  if (isLoading) {
    return <div className="loading-container">در حال بارگذاری دوره‌ها...</div>;
  }

  if (isError) {
    return <div className="error-container">خطا در دریافت اطلاعات: {error.message}</div>;
  }

  // ۳. بررسی صریح برای اینکه مطمئن شویم courses یک آرایه است
  if (!Array.isArray(courses) || courses.length === 0) {
    return (
      <div className="container">
        <h1 className="page-title">پنل مدیریت استاد</h1>
        <p className="empty-message">در حال حاضر هیچ دوره‌ای به شما اختصاص داده نشده است.</p>
      </div>
    );
  }

  return (
    <div className="container">
      <h1 className="page-title">پنل مدیریت استاد</h1>
      <h2 className="section-title">دوره‌های من</h2>
      <div className="grid-container">
        {courses.map(course => (
          <div key={course.id} className="card">
            <h3 className="card-title">{course.title}</h3>
            {/* اضافه کردن بررسی برای وجود فیلدها قبل از نمایش */}
            {course.level && <p className="card-meta">سطح: {course.level}</p>}
            {course.schedule && <p className="card-meta">برنامه: {course.schedule}</p>}
            <div className="card-actions">
              <Link to={`/teacher/course/${course.id}/students`} className="button">مدیریت قرآن‌آموزان</Link>
              <Link to={`/teacher/course/${course.id}/homeworks`} className="button">مدیریت تکالیف</Link>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TeacherDashboardPage;