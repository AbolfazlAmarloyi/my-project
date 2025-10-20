# teachers/serializers.py

from rest_framework import serializers
from quran.models import *
from accounts.serializers import *

class CourseSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseSession
        fields = ('id', 'course', 'title', 'session_date')
        read_only_fields = ('course',) # دوره از URL خوانده می‌شود

class StudentForAttendanceSerializer(serializers.ModelSerializer):
    """سریالایزر برای نمایش اطلاعات دانش‌آموز"""
    user = UserDetailsSerializer(read_only=True)
    class Meta:
        model = CourseRegistration
        fields = ('id', 'user')

class AttendanceSerializer(serializers.ModelSerializer):
    """سریالایزر برای نمایش وضعیت حضور و غیاب یک دانش‌آموز"""
    class Meta:
        model = Attendance
        fields = ('registration', 'status', 'notes')

class SessionAttendanceSerializer(serializers.Serializer):
    """
    سریالایزر اصلی که لیست دانش‌آموزان و وضعیت حضورغیاب آنها را نشان می‌دهد
    """
    registration = StudentForAttendanceSerializer(read_only=True)
    status = serializers.CharField(source='attendance.status', allow_null=True)
    notes = serializers.CharField(source='attendance.notes', allow_null=True)

# teachers/serializers.py


# ↓↓↓ سریالایزر برای ایجاد و لیست کردن تکالیف توسط استاد ↓↓↓
class HomeworkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Homework
        fields = ('id', 'course', 'title', 'description', 'attachment', 'due_date', 'created_at')
        read_only_fields = ('course',)

# ↓↓↓ سریالایزر برای نمایش پاسخ‌های ارسالی دانش‌آموزان ↓↓↓
class SubmissionListSerializer(serializers.ModelSerializer):
    student = UserDetailsSerializer(read_only=True)
    class Meta:
        model = Submission
        fields = ('id', 'student', 'submitted_at', 'grade')

# ↓↓↓ سریالایزر برای مشاهده جزئیات و نمره‌دهی به یک پاسخ ↓↓↓
class SubmissionDetailSerializer(serializers.ModelSerializer):
    student = UserDetailsSerializer(read_only=True)
    homework = HomeworkSerializer(read_only=True)
    class Meta:
        model = Submission
        fields = ('id', 'homework', 'student', 'content', 'submitted_file', 'submitted_at', 'grade', 'feedback', 'graded_at')
        read_only_fields = ('student', 'homework', 'content', 'submitted_file', 'submitted_at')