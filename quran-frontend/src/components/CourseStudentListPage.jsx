// src/components/CourseStudentListPage.jsx

import React from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import apiClient from '../api';

// تابع برای دریافت لیست دانش‌آموزان یک دوره
const fetchCourseStudents = async (courseId) => {
  const { data } = await apiClient.get(`/quran/teacher/courses/${courseId}/students/`);
  // این API لیست ثبت‌نام‌ها را برمی‌گرداند
  return data.results || data;
};

// تابع برای دریافت عنوان دوره (برای نمایش در بالای صفحه)
const fetchCourseDetail = async (courseId) => {
    const { data } = await apiClient.get(`/quran/courses/${courseId}/`);
    return data;
};

const CourseStudentListPage = () => {
  const { courseId } = useParams();
  const navigate = useNavigate();

  // کوئری برای دریافت لیست دانش‌آموزان
  const { 
    data: registrations, 
    isLoading: isLoadingStudents, 
    isError: isErrorStudents, 
    error: studentsError 
  } = useQuery({
    queryKey: ['courseStudents', courseId],
    queryFn: () => fetchCourseStudents(courseId),
  });

  // کوئری برای دریافت اطلاعات دوره
  const { data: course, isLoading: isLoadingCourse } = useQuery({
      queryKey: ['course', courseId],
      queryFn: () => fetchCourseDetail(courseId),
  });

  const isLoading = isLoadingStudents || isLoadingCourse;

  if (isLoading) {
    return <div className="loading-container">در حال بارگذاری اطلاعات...</div>;
  }

  if (isErrorStudents) {
    return <div className="error-container">خطا در دریافت لیست دانش‌آموزان: {studentsError.message}</div>;
  }

  return (
    <div className="container">
      <div className="page-header">
        <div>
          <h1 className="page-title">مدیریت قرآن‌آموزان</h1>
          {course && <p className="page-subtitle">دوره: {course.title}</p>}
        </div>
        <button onClick={() => navigate(-1)} className="button secondary">بازگشت</button>
      </div>

      {(!registrations || registrations.length === 0) ? (
        <p className="empty-message">هنوز هیچ قرآن‌آموزی در این دوره ثبت‌نام نکرده است.</p>
      ) : (
        <div className="table-container card">
          <table className="custom-table">
            <thead>
              <tr>
                <th>نام و نام خانوادگی</th>
                <th>شماره تماس</th>
                <th>سطح فعلی</th>
                <th>عملیات</th>
              </tr>
            </thead>
            <tbody>
              {registrations.map(reg => (
                <tr key={reg.id}>
                  <td>{reg.full_name}</td>
                  <td>{reg.mobile_number}</td>
                  <td>{reg.current_level}</td>
                  <td>
                    <div className="table-actions">
                      {/* این لینک‌ها برای قابلیت‌های آینده هستند */}
                      <Link to={`/teacher/student/${reg.user}/attendance`} className="button small">حضور و غیاب</Link>
                      <Link to={`/teacher/student/${reg.user}/submissions`} className="button small secondary">تکالیف ارسالی</Link>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default CourseStudentListPage;