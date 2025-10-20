# quran/serializers.py

from rest_framework import serializers
from .models import *
from django.contrib.auth import get_user_model

# =================================================================
# === سریالایزرهای پایه و کمکی (باید اول تعریف شوند) ===
# =================================================================

# این سریالایزر چون توسط دیگران استفاده می‌شود، به بالای فایل منتقل شد
class SimpleUserSerializer(serializers.ModelSerializer):
    # یک فیلد جدید برای نمایش نام کامل فارسی اضافه می‌کنیم
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = get_user_model()
        # فیلدهای first_name, last_name و full_name را به لیست اضافه می‌کنیم
        fields = ['id', 'username', 'role', 'first_name', 'last_name', 'full_name']

class AyahSerializer(serializers.ModelSerializer):
    surah_number = serializers.IntegerField(source='surah.number', read_only=True)
    surah_name = serializers.CharField(source='surah.name', read_only=True)

    class Meta:
        model = Ayah
        fields = [
            'surah_number',
            'surah_name',
            'number_in_surah', 
            'text_arabic', 
            'text_farsi',
        ]

# =================================================================
# === سریالایزرهای اصلی برنامه ===
# =================================================================

class SurahDetailSerializer(serializers.ModelSerializer):
    ayahs = AyahSerializer(many=True, read_only=True)
    revelation_place = serializers.CharField(source='get_revelation_place_display', read_only=True)

    class Meta:
        model = Surah
        fields = [
            'number', 
            'name', 
            'translation_farsi', 
            'revelation_place',
            'juz_info',
            'ayahs',
        ]

class SurahListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Surah
        fields = ['id', 'number', 'name', 'translation_farsi']

class UserFavoriteSurahSerializer(serializers.ModelSerializer):
    number = serializers.IntegerField(source='surah.number', read_only=True)
    name = serializers.CharField(source='surah.name', read_only=True)
    translation_farsi = serializers.CharField(source='surah.translation_farsi', read_only=True)

    class Meta:
        model = FavoriteSurah
        fields = ['number', 'name', 'translation_farsi']

class FavoriteSurahSerializer(serializers.ModelSerializer):
    class Meta:
        model = FavoriteSurah
        fields = ['id', 'user', 'surah']

class ReciterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reciter
        fields = ['id', 'name', 'style', 'photo']

# --- این سریالایزر باید به شکل زیر اصلاح شود ---
class AudioFileSerializer(serializers.ModelSerializer):
    ayah_number = serializers.IntegerField(source='ayah.number_in_surah', read_only=True)
    surah_name = serializers.CharField(source='ayah.surah.name', read_only=True)
    # ما از یک فیلد سفارشی برای ساخت آدرس کامل استفاده می‌کنیم
    audio_file_url = serializers.SerializerMethodField()

    class Meta:
        model = AudioFile
        # فیلد جدید را به لیست اضافه کرده و فیلد قدیمی را حذف می‌کنیم
        fields = ['id', 'surah_name', 'ayah_number', 'audio_file_url']

    def get_audio_file_url(self, obj):
        request = self.context.get('request')
        if request and obj.audio_file:
            return request.build_absolute_uri(obj.audio_file.url)
        return None

        
class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'file', 'cover_image']

class BookCollectionSerializer(serializers.ModelSerializer):
    books = BookSerializer(many=True, read_only=True)

    class Meta:
        model = BookCollection
        fields = ['id', 'title', 'description', 'cover_image', 'books']

class CourseSerializer(serializers.ModelSerializer):
    level = serializers.CharField(source='get_level_display')

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'instructor', 'level', 'schedule', 'is_active']

class CourseRegistrationSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = CourseRegistration
        fields = [
            'user', 'course', 'full_name', 'national_id', 'birth_date_shamsi',
            'mobile_number', 'father_name', 'current_level',
        ]

class UserCourseRegistrationSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)

    class Meta:
        model = CourseRegistration
        fields = ['id', 'registration_date', 'course', 'full_name']

class PublicChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ['id', 'text']

class QuestionSerializer(serializers.ModelSerializer):
    choices = PublicChoiceSerializer(many=True, read_only=True)
    class Meta:
        model = Question
        fields = ['id', 'text', 'order', 'choices']

class CompetitionDetailSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    class Meta:
        model = Competition
        fields = ['id', 'title', 'description', 'start_date', 'end_date', 'questions']

class CompetitionListSerializer(serializers.ModelSerializer):
    start_date = serializers.DateTimeField(format="%Y-%m-%dT%H:%M:%S", read_only=True)
    end_date = serializers.DateTimeField(format="%Y-%m-%dT%H:%M:%S", read_only=True)
    
    class Meta:
        model = Competition
        fields = ['id', 'title', 'description', 'start_date', 'end_date']

class UserCompetitionResultSerializer(serializers.ModelSerializer):
    competition = serializers.StringRelatedField()
    class Meta:
        model = UserCompetitionResult
        fields = ['competition', 'score', 'total_questions', 'completed_at']

# === سریالایزر پروفایل کاربر (که از سریالایزرهای بالا استفاده می‌کند) ===
class UserProfileSerializer(serializers.ModelSerializer):
    favorite_surahs = UserFavoriteSurahSerializer(many=True, read_only=True)
    course_registrations = UserCourseRegistrationSerializer(many=True, read_only=True)
    competition_results = UserCompetitionResultSerializer(many=True, read_only=True)

    class Meta:
        model = get_user_model()
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'role',
            'favorite_surahs', 'course_registrations', 'competition_results',
        ]

# =================================================================
# === سریالایزرهای بخش پیام‌رسان (که به SimpleUserSerializer نیاز دارند) ===
# =================================================================

class MessageSerializer(serializers.ModelSerializer):
    # حالا بدون خطا کار می‌کند چون SimpleUserSerializer قبلاً تعریف شده
    sender = SimpleUserSerializer(read_only=True)
    class Meta:
        model = Message
        fields = ['id', 'sender', 'text', 'sent_at', 'is_read', 'conversation']

class ConversationListSerializer(serializers.ModelSerializer):
    participants = SimpleUserSerializer(many=True, read_only=True)
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'participants', 'last_message']

    def get_last_message(self, obj):
        last_msg = obj.messages.last()
        if last_msg:
            # از MessageSerializer استفاده می‌کنیم که حالا بدون خطا کار می‌کند
            return MessageSerializer(last_msg).data
        return None

class ConversationDetailSerializer(serializers.ModelSerializer):
    participants = SimpleUserSerializer(many=True, read_only=True)
    messages = MessageSerializer(many=True, read_only=True)
    class Meta:
        model = Conversation
        fields = ['id', 'participants', 'messages']

# =================================================================
# === سریالایزر تکالیف (Homework) ===
# =================================================================

class HomeworkSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='course_registration.full_name', read_only=True)
    
    class Meta:
        model = Homework
        fields = [
            'id', 'course_registration', 'title', 'description', 
            'submission_file', 'submitted_at', 'status', 
            'feedback', 'grade', 'checked_at', 'student_name'
        ]
        read_only_fields = [
            'submitted_at', 'status', 'feedback', 
            'grade', 'checked_at', 'student_name'
        ]
    
    def create(self, validated_data):
        if 'course_registration' not in validated_data:
            validated_data['course_registration'] = self.context['course_registration']
        return super().create(validated_data)

class MyAttendanceSerializer(serializers.ModelSerializer):
    """
    سریالایزر برای نمایش تاریخچه حضور و غیاب یک دانش‌آموز در یک دوره.
    """
    # اطلاعات جلسه را به صورت خوانا از مدل مرتبط (session) می‌گیریم
    session_title = serializers.CharField(source='session.title', read_only=True)
    session_date = serializers.DateTimeField(source='session.session_date', read_only=True)

    class Meta:
        model = Attendance
        fields = ('session_title', 'session_date', 'status', 'notes')
    
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'message', 'is_read', 'created_at', 'link')

class SubmissionSerializer(serializers.ModelSerializer):
    """
    سریالایزر برای ارسال و مشاهده پاسخ تکلیف.
    """
    # برای نمایش خواناتر، نام دانش‌آموز را هم اضافه می‌کنیم
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)

    class Meta:
        model = Submission
        fields = (
            'id', 
            'homework', 
            'student', 
            'student_name',
            'content', 
            'submitted_file', 
            'submitted_at', 
            'grade', 
            'feedback'
        )
        read_only_fields = ('student', 'student_name', 'submitted_at', 'grade', 'feedback')


class DashboardHomeworkSerializer(serializers.ModelSerializer):
    """سریالایزر خلاصه تکالیف برای داشبورد."""
    course_title = serializers.CharField(source='course.title', read_only=True)
    class Meta:
        model = Homework
        fields = ('id', 'title', 'due_date', 'course_title')

class DashboardSubmissionSerializer(serializers.ModelSerializer):
    """سریالایزر خلاصه پاسخ‌های نمره‌دهی شده برای داشبورد دانش‌آموز."""
    homework_title = serializers.CharField(source='homework.title', read_only=True)
    class Meta:
        model = Submission
        fields = ('id', 'homework_title', 'grade', 'graded_at')

class DashboardTeacherSubmissionSerializer(serializers.ModelSerializer):
    """سریالایزر خلاصه پاسخ‌های نیازمند بررسی برای داشبورد استاد."""
    homework_title = serializers.CharField(source='homework.title', read_only=True)
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    class Meta:
        model = Submission
        fields = ('id', 'homework_title', 'student_name', 'submitted_at')

class DashboardSessionSerializer(serializers.ModelSerializer):
    """سریالایزر خلاصه جلسات برای داشبورد استاد."""
    course_title = serializers.CharField(source='course.title', read_only=True)
    class Meta:
        model = CourseSession
        fields = ('id', 'title', 'session_date', 'course_title')