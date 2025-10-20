# teachers/urls.py

from django.urls import path
from .views import (
    CourseSessionListCreateView, 
    SessionAttendanceView,
    HomeworkViewSet,
    SubmissionViewSet
)

app_name = 'teachers'

urlpatterns = [
    # --- مسیرهای حضور و غیاب (بدون تغییر) ---
    path('courses/<int:course_id>/sessions/', CourseSessionListCreateView.as_view(), name='course-sessions'),
    path('sessions/<int:session_id>/attendance/', SessionAttendanceView.as_view(), name='session-attendance'),

    # --- مسیرهای جدید برای مدیریت تکالیف ---
    
    # لیست تکالیف یک دوره و ایجاد تکلیف جدید برای آن
    # GET, POST -> /api/teacher/courses/<int:course_id>/homeworks/
    path(
        'courses/<int:course_id>/homeworks/', 
        HomeworkViewSet.as_view({'get': 'list', 'post': 'create'}), 
        name='course-homeworks'
    ),
    
    # مشاهده، آپدیت و حذف یک تکلیف خاص
    # GET, PUT, PATCH, DELETE -> /api/teacher/homeworks/<int:pk>/
    path(
        'homeworks/<int:pk>/',
        HomeworkViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}),
        name='homework-detail'
    ),

    # لیست پاسخ‌های ارسالی برای یک تکلیف
    # GET -> /api/teacher/homeworks/<int:homework_id>/submissions/
    path(
        'homeworks/<int:homework_id>/submissions/',
        SubmissionViewSet.as_view({'get': 'list'}),
        name='homework-submissions'
    ),

    # مشاهده جزئیات یک پاسخ و نمره‌دهی به آن
    # GET -> /api/teacher/submissions/<int:pk>/
    path(
        'submissions/<int:pk>/',
        SubmissionViewSet.as_view({'get': 'retrieve'}),
        name='submission-detail'
    ),

    # مسیر سفارشی برای نمره‌دهی
    # POST -> /api/teacher/submissions/<int:pk>/grade/
    path(
        'submissions/<int:pk>/grade/',
        SubmissionViewSet.as_view({'post': 'grade'}),
        name='submission-grade'
    )
]