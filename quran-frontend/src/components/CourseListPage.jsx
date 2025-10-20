// src/components/CourseListPage.jsx

import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import apiClient from '../api';

const CourseListPage = () => {
    const [courses, setCourses] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const fetchCourses = async () => {
            try {
                setLoading(true);
                // --- آدرس API با افزودن /quran اصلاح شد ---
                const response = await apiClient.get('/quran/courses/');
                setCourses(response.data.results);
                setError(null);
            } catch (err) {
                setError('خطا در دریافت لیست دوره‌ها. لطفاً دوباره تلاش کنید.');
                console.error('Error fetching courses:', err);
            } finally {
                setLoading(false);
            }
        };

        fetchCourses();
    }, []);

    if (loading) {
        return <div className="loading-spinner">درحال بارگذاری دوره‌ها...</div>;
    }

    if (error) {
        return <div className="error-message">{error}</div>;
    }

    return (
        <div className="page-container">
            <h2 className="page-title">دوره‌های آموزشی</h2>
            <div className="course-list-grid">
                {courses.length > 0 ? (
                    courses.map(course => (
                        <div key={course.id} className="course-card card">
                            <h3>{course.title}</h3>
                            <p className="course-level-badge">{course.level}</p>
                            <p className="course-description">{course.description.substring(0, 100)}...</p>
                            <div className="course-card-footer">
                                <Link to={`/course/${course.id}`} className="submit-btn">
                                    مشاهده جزئیات
                                </Link>
                            </div>
                        </div>
                    ))
                ) : (
                    <p>در حال حاضر هیچ دوره فعالی وجود ندارد.</p>
                )}
            </div>
        </div>
    );
};

export default CourseListPage;