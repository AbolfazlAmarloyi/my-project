// src/components/CourseDetailPage.jsx
// نسخه نهایی با استفاده از Zustand و کلید اصلاح شده برای ثبت‌نام

import React, { useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import apiClient from '../api';
import { useAuth } from '../AuthContext';
import CourseRegistrationModal from './CourseRegistrationModal';
import useModalStore from '../modalStore';

const fetchCourseDetail = async (courseId) => {
  const { data } = await apiClient.get(`/quran/courses/${courseId}/`);
  return data;
};

const registerForCourse = async (registrationData) => {
  const { data } = await apiClient.post('/quran/courses/register/', registrationData);
  return data;
};

const CourseDetailPage = () => {
  const { courseId } = useParams();
  const { user } = useAuth();
  const queryClient = useQueryClient();

  // state مودال از مخزن سراسری Zustand خوانده می‌شود
  const { isCourseModalOpen, openCourseModal, closeCourseModal } = useModalStore();

  const { data: course, isLoading, isError, error } = useQuery({
    queryKey: ['course', courseId],
    queryFn: () => fetchCourseDetail(courseId),
  });

  const registrationMutation = useMutation({
    mutationFn: registerForCourse,
    onSuccess: (data) => {
      closeCourseModal();
      // پیام موفقیت را از پاسخ بک‌اند نمایش می‌دهیم
      alert(data.status || 'ثبت‌نام با موفقیت انجام شد!');
      queryClient.invalidateQueries({ queryKey: ['course', courseId] });
    },
    onError: (err) => {
      // نمایش خطای دقیق‌تر از سمت سرور
      const errorMessage = err.response?.data?.error || err.response?.data?.detail || "خطا در فرآیند ثبت‌نام.";
      alert(errorMessage);
    },
  });

  const handleRegistrationSubmit = useCallback((formData) => {
    // *** راه حل اصلی مشکل اینجا اعمال شده است ***
    // کلید 'course_id' به 'course' تغییر کرد تا با سریالایزر بک‌اند مطابقت داشته باشد
    const completeData = { ...formData, course: courseId };
    registrationMutation.mutate(completeData);
  }, [courseId, registrationMutation]);

  if (isLoading) return <div className="loading-container">در حال بارگذاری جزئیات دوره...</div>;
  if (isError) return <div className="error-container">خطا در دریافت اطلاعات: {error.message}</div>;
  if (!course) return <div className="container">دوره مورد نظر یافت نشد.</div>;

  return (
    <>
      {isCourseModalOpen && (
        <CourseRegistrationModal
          courseTitle={course.title}
          onClose={closeCourseModal}
          onSubmit={handleRegistrationSubmit}
          isSubmitting={registrationMutation.isPending}
        />
      )}
      <div className="container">
        <h1 className="page-title">{course.title}</h1>
        <div className="card course-details-card">
          <p className="card-meta"><strong>استاد:</strong> {course.instructor_name || 'نامشخص'}</p>
          <p className="card-meta"><strong>سطح:</strong> {course.level}</p>
          <p className="card-meta"><strong>برنامه:</strong> {course.schedule}</p>
          <p className="course-description">{course.description}</p>
        </div>
        <div className="card-actions">
          {user ? (
            <button
              onClick={openCourseModal}
              className="button"
              disabled={course.is_registered}
            >
              {course.is_registered ? 'شما در این دوره ثبت‌نام کرده‌اید' : 'ثبت‌نام در این دوره'}
            </button>
          ) : (
            <p>برای ثبت‌نام در دوره‌ها، لطفاً ابتدا <Link to="/login">وارد حساب کاربری خود شوید</Link>.</p>
          )}
        </div>
      </div>
    </>
  );
};

export default CourseDetailPage;