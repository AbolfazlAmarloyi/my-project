# quran/views.py

# Django & DRF Imports
from django.http import JsonResponse
from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework import viewsets, generics, status, permissions
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.filters import OrderingFilter
import random
# Local Imports
from .models import (
    Surah, Reciter, AudioFile, FavoriteSurah, BookCollection, 
    Course, CourseRegistration, Competition, Choice, UserCompetitionResult, 
    Conversation, Message, Homework, CourseSession, Attendance, Submission
)
from .serializers import *
from .permissions import IsTeacher, IsStudent # <-- IsStudent اضافه شد

# === API Views ===

class SurahViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Surah.objects.all()
    lookup_field = 'number'
    filter_backends = [OrderingFilter]
    ordering_fields = ['number', 'name', 'revelation_order']
    permission_classes = [AllowAny] # عمومی

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return SurahDetailSerializer
        return SurahListSerializer

class ReciterViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Reciter.objects.all()
    serializer_class = ReciterSerializer
    permission_classes = [AllowAny] # عمومی

class PlaylistAPIView(generics.ListAPIView):
    serializer_class = AudioFileSerializer
    permission_classes = [AllowAny] # عمومی
    def get_queryset(self):
        surah_number = self.kwargs['surah_number']
        reciter_id = self.kwargs['reciter_id']
        return AudioFile.objects.filter(
            ayah__surah__number=surah_number,
            reciter_id=reciter_id
        ).order_by('ayah__number_in_surah')

class ToggleFavoriteAPIView(APIView):
    permission_classes = [IsAuthenticated] # محافظت شده
    def post(self, request):
        surah_id = request.data.get('surah_id')
        if not surah_id:
            return Response({"error": "surah_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            surah = Surah.objects.get(id=surah_id)
        except Surah.DoesNotExist:
            return Response({"error": "Surah not found"}, status=status.HTTP_404_NOT_FOUND)
        
        fav, created = FavoriteSurah.objects.get_or_create(user=request.user, surah=surah)
        
        if created:
            return Response({"status": "added"}, status=status.HTTP_201_CREATED)
        else:
            fav.delete()
            return Response({"status": "removed"}, status=status.HTTP_200_OK)

class FavoriteSurahListAPIView(generics.ListAPIView):
    serializer_class = SurahListSerializer
    permission_classes = [IsAuthenticated] # محافظت شده
    
    # === مشکل اصلی اینجا بود و اصلاح شد ===
    def get_queryset(self):
        # این متد queryset را برای سریالایزر آماده می‌کند
        favorite_surah_ids = FavoriteSurah.objects.filter(user=self.request.user).values_list('surah_id', flat=True)
        return Surah.objects.filter(id__in=favorite_surah_ids)

# --- Book Collection Views ---
class BookCollectionListView(generics.ListAPIView):
    queryset = BookCollection.objects.all()
    serializer_class = BookCollectionSerializer
    permission_classes = [AllowAny] # عمومی

class BookCollectionDetailView(generics.RetrieveAPIView):
    queryset = BookCollection.objects.all()
    serializer_class = BookCollectionSerializer
    permission_classes = [AllowAny] # عمومی

# --- Course Views ---
class CourseListView(generics.ListAPIView):
    queryset = Course.objects.filter(is_active=True)
    serializer_class = CourseSerializer
    permission_classes = [AllowAny] # عمومی

class CourseDetailView(generics.RetrieveAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [AllowAny] # عمومی

class CourseRegisterView(APIView):
    permission_classes = [IsAuthenticated] # محافظت شده
    def post(self, request, *args, **kwargs):
        serializer = CourseRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            course = serializer.validated_data['course']
            if not course.is_active:
                return Response({"error": "این دوره فعال نیست"}, status=status.HTTP_400_BAD_REQUEST)
            if CourseRegistration.objects.filter(user=request.user, course=course).exists():
                return Response({"status": "شما قبلاً در این دوره ثبت‌نام کرده‌اید"}, status=status.HTTP_200_OK)
            serializer.save(user=request.user)
            return Response({"status": "ثبت‌نام شما با موفقیت انجام شد"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# --- User Profile View ---
# quran/views.py

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # مستقیماً آبجکت user را به سریالایزر می‌دهیم
        # سریالایزر خودش تمام اطلاعات مرتبط را استخراج می‌کند
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)


# --- Competition Views ---
class CompetitionListView(generics.ListAPIView):
    serializer_class = CompetitionListSerializer
    permission_classes = [AllowAny] # عمومی
    def get_queryset(self):
        now = timezone.now()
        return Competition.objects.filter(is_active=True, start_date__lte=now, end_date__gte=now)

class CompetitionDetailView(generics.RetrieveAPIView):
    queryset = Competition.objects.all()
    serializer_class = CompetitionDetailSerializer
    permission_classes = [IsAuthenticated] # محافظت شده

class SubmitCompetitionView(APIView):
    permission_classes = [IsAuthenticated] # محافظت شده
    def post(self, request, *args, **kwargs):
        competition_id = request.data.get('competition_id')
        answers = request.data.get('answers')
        if not competition_id or not answers:
            return Response({"error": "اطلاعات ارسالی ناقص است."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            competition = Competition.objects.get(id=competition_id)
        except Competition.DoesNotExist:
            return Response({"error": "مسابقه یافت نشد."}, status=status.HTTP_404_NOT_FOUND)
        if UserCompetitionResult.objects.filter(user=request.user, competition=competition).exists():
            return Response({"error": "شما قبلاً در این مسابقه شرکت کرده‌اید."}, status=status.HTTP_400_BAD_REQUEST)
        
        score = 0
        total_questions = competition.questions.count()
        correct_choices = Choice.objects.filter(question__competition=competition, is_correct=True).values('question_id', 'id')
        correct_choices_dict = {item['question_id']: item['id'] for item in correct_choices}

        for question_id, choice_id in answers.items():
            correct_choice_id = correct_choices_dict.get(int(question_id))
            if correct_choice_id and int(choice_id) == correct_choice_id:
                score += 1
        
        UserCompetitionResult.objects.create(user=request.user, competition=competition, score=score, total_questions=total_questions)
        return Response({"message": "پاسخنامه شما با موفقیت ثبت شد!", "score": score, "total_questions": total_questions}, status=status.HTTP_200_OK)

# --- Messaging Views ---
class ConversationListView(generics.ListAPIView):
    serializer_class = ConversationListSerializer
    permission_classes = [IsAuthenticated] # محافظت شده
    def get_queryset(self):
        return self.request.user.conversations.all()

class ConversationDetailView(generics.RetrieveAPIView):
    serializer_class = ConversationDetailSerializer
    permission_classes = [IsAuthenticated] # محافظت شده
    queryset = Conversation.objects.all()
    def get(self, request, *args, **kwargs):
        conversation = self.get_object()
        conversation.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)
        return super().get(request, *args, **kwargs)

class SendMessageView(APIView):
    permission_classes = [IsAuthenticated] # محافظت شده
    def post(self, request, *args, **kwargs):
        recipient_id = request.data.get('recipient_id')
        text = request.data.get('text')
        if not recipient_id or not text:
            return Response({"error": "گیرنده و متن پیام الزامی است."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            recipient = get_user_model().objects.get(id=recipient_id)
        except get_user_model().DoesNotExist:
            return Response({"error": "کاربر گیرنده یافت نشد."}, status=status.HTTP_404_NOT_FOUND)
        
        conversation = Conversation.objects.filter(participants=request.user).filter(participants=recipient).first()
        if not conversation:
            conversation = Conversation.objects.create()
            conversation.participants.add(request.user, recipient)
        
        message = Message.objects.create(conversation=conversation, sender=request.user, text=text)
        return Response(MessageSerializer(message).data, status=status.HTTP_201_CREATED)

class TeacherListView(generics.ListAPIView):
    serializer_class = SimpleUserSerializer
    permission_classes = [IsAuthenticated] # محافظت شده
    def get_queryset(self):
        user = self.request.user
        if user.role == 'teacher':
            return get_user_model().objects.none()
        registered_courses = Course.objects.filter(registrations__user=user)
        teacher_ids = registered_courses.values_list('instructor_id', flat=True).distinct()
        return get_user_model().objects.filter(id__in=teacher_ids)

# --- Teacher Panel Views ---

class TeacherCourseListView(generics.ListAPIView):
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated, IsTeacher] # <-- استفاده از پرمیشن صحیح

    def get_queryset(self):
        # راه حل صحیح: فیلتر بر اساس آبجکت کاربر (استاد)
        return Course.objects.filter(instructor=self.request.user)

class CourseStudentListView(generics.ListAPIView):
    serializer_class = CourseRegistrationSerializer
    permission_classes = [IsAuthenticated, IsTeacher] # <-- استفاده از پرمیشن صحیح

    def get_queryset(self):
        course_id = self.kwargs.get('course_id')
        # استاد فقط می‌تواند لیست دانش‌آموزان دوره‌های خودش را ببیند
        return CourseRegistration.objects.filter(
            course_id=course_id, 
            course__instructor=self.request.user
        )

class HomeworkViewSet(viewsets.ModelViewSet):
    serializer_class = HomeworkSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'teacher':
            return Homework.objects.filter(course_registration__course__instructor=user)
        return Homework.objects.filter(course_registration__user=user)

    # ↓↓↓ این متد جایگزین می‌شود ↓↓↓
    def perform_create(self, serializer):
        # دانش‌آموز فقط برای ثبت‌نام خودش می‌تواند تکلیف ارسال کند
        registration_id = self.request.data.get('course_registration')
        
        # ابتدا بررسی می‌کنیم که ثبت‌نامی با آیدی ارسال شده، متعلق به کاربر لاگین کرده باشد
        registration = get_object_or_404(
            CourseRegistration, 
            id=registration_id, 
            user=self.request.user
        )
        
        # اگر کاربر استاد نباشد و بخواهد برای کسی دیگر تکلیف ثبت کند، این کد خطا می‌دهد
        # این خط اضافی برای اطمینان بیشتر است، چون کوئری بالا خودش این کار را انجام می‌دهد
        if self.request.user.role != 'teacher' and registration.user != self.request.user:
            raise PermissionDenied("شما اجازه ارسال تکلیف برای این ثبت‌نام را ندارید.")
            
        serializer.save(course_registration=registration)

    def perform_update(self, serializer):
        if self.request.user.role != 'teacher':
            raise PermissionDenied("شما اجازه ویرایش این تکلیف را ندارید.")
        serializer.save(status='checked', checked_at=timezone.now())


class MyHomeworkListView(generics.ListAPIView):
    """
    API برای نمایش لیست تمام تکالیف فعال برای دوره‌هایی که دانش‌آموز ثبت‌نام کرده.
    URL: /api/student/my-homeworks/
    """
    serializer_class = HomeworkSerializer
    permission_classes = [IsAuthenticated, IsStudent]

    def get_queryset(self):
        user = self.request.user
        # ابتدا دوره‌هایی که کاربر در آن‌ها ثبت‌نام کرده را پیدا می‌کنیم
        registered_courses = CourseRegistration.objects.filter(user=user).values_list('course_id', flat=True)
        # سپس تمام تکالیف مربوط به آن دوره‌ها را برمی‌گردانیم
        return Homework.objects.filter(course_id__in=registered_courses).select_related('course__instructor')


class SubmitSubmissionView(generics.CreateAPIView):
    """
    API برای ارسال پاسخ یک تکلیف توسط دانش‌آموز.
    URL: /api/student/submissions/
    """
    serializer_class = SubmissionSerializer
    permission_classes = [IsAuthenticated, IsStudent]

    def perform_create(self, serializer):
        homework = serializer.validated_data.get('homework')
        user = self.request.user

        # ۱. بررسی می‌کنیم که آیا دانش‌آموز در دوره مربوط به این تکلیف ثبت‌نام کرده است یا خیر
        registration = get_object_or_404(
            CourseRegistration,
            user=user,
            course=homework.course
        )

        # ۲. بررسی می‌کنیم که آیا مهلت ارسال تکلیف تمام نشده است
        if homework.due_date < timezone.now():
            raise ValidationError("مهلت ارسال این تکلیف به پایان رسیده است.")

        # ۳. بررسی می‌کنیم که آیا دانش‌آموز قبلاً برای این تکلیف پاسخی ارسال کرده است
        if Submission.objects.filter(homework=homework, student=user).exists():
            raise ValidationError("شما قبلاً برای این تکلیف پاسخی ارسال کرده‌اید.")

        # اگر همه شرایط درست بود، پاسخ را به نام کاربر لاگین کرده ذخیره می‌کنیم
        serializer.save(
            student=user,
            course_registration=registration
        )


class MyAttendanceHistoryView(generics.ListAPIView):
    """
    API برای نمایش تاریخچه کامل حضور و غیاب یک دانش‌آموز در یک دوره خاص.
    URL: /api/student/courses/<int:course_id>/my-attendance/
    """
    serializer_class = MyAttendanceSerializer
    permission_classes = [IsAuthenticated, IsStudent]

    def get_queryset(self):
        user = self.request.user
        course_id = self.kwargs.get('course_id')

        # ۱. ابتدا بررسی می‌کنیم که آیا دانش‌آموز اصلاً در این دوره ثبت‌نام کرده است یا خیر
        is_registered = CourseRegistration.objects.filter(user=user, course_id=course_id).exists()
        if not is_registered:
            # اگر ثبت‌نام نکرده باشد، لیست خالی برمی‌گردانیم تا اطلاعاتی فاش نشود
            return Attendance.objects.none()

        # ۲. اگر ثبت‌نام کرده بود، تمام رکوردهای حضور و غیاب او در آن دوره را برمی‌گردانیم
        return Attendance.objects.filter(
            registration__user=user,
            session__course_id=course_id
        ).select_related('session').order_by('session__session_date')

# ↓↓↓ این ویوست را به انتهای فایل اضافه کنید ↓↓↓
class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet برای مشاهده و مدیریت اعلانات کاربر.
    """
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # هر کاربر فقط اعلانات خودش را می‌بیند
        return self.request.user.notifications.all()

    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """
        یک اکشن سفارشی برای علامت زدن تمام اعلانات به عنوان خوانده شده.
        URL: /api/notifications/mark_all_as_read/
        """
        self.get_queryset().update(is_read=True)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """
        یک اکشن سفارشی برای علامت زدن یک اعلان خاص به عنوان خوانده شده.
        URL: /api/notifications/<pk>/mark_as_read/
        """
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response(status=status.HTTP_204_NO_CONTENT)

# ↓↓↓ ویو جدید برای داشبورد ↓↓↓
class DashboardView(APIView):
    """
    API برای نمایش اطلاعات داشبورد بر اساس نقش کاربر.
    URL: /api/dashboard/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user
        if user.role == 'student':
            return self.get_student_dashboard(user)
        elif user.role == 'teacher':
            return self.get_teacher_dashboard(user)
        return Response(status=status.HTTP_403_FORBIDDEN)

    def get_student_dashboard(self, user):
        # تکالیف پیش رو
        registered_courses = user.registrations.values_list('course_id', flat=True)
        upcoming_homeworks = Homework.objects.filter(
            course_id__in=registered_courses,
            due_date__gte=timezone.now()
        ).order_by('due_date')[:3]

        # آخرین نمرات
        recent_grades = Submission.objects.filter(
            student=user,
            grade__isnull=False
        ).order_by('-graded_at')[:3]

        # اعلانات خوانده نشده
        unread_notifications = user.notifications.filter(is_read=False)[:5]

        data = {
            'upcoming_homeworks': DashboardHomeworkSerializer(upcoming_homeworks, many=True).data,
            'recent_grades': DashboardSubmissionSerializer(recent_grades, many=True).data,
            'unread_notifications': NotificationSerializer(unread_notifications, many=True).data
        }
        return Response(data)

    def get_teacher_dashboard(self, user):
        # پاسخ‌های نیازمند بررسی
        pending_submissions = Submission.objects.filter(
            homework__course__instructor=user,
            grade__isnull=True
        ).order_by('-submitted_at')[:5]

        # جلسات امروز
        today = timezone.now().date()
        todays_sessions = CourseSession.objects.filter(
            course__instructor=user,
            session_date__date=today
        ).order_by('session_date')

        data = {
            'pending_submissions': DashboardTeacherSubmissionSerializer(pending_submissions, many=True).data,
            'todays_sessions': DashboardSessionSerializer(todays_sessions, many=True).data
        }
        return Response(data)

class SendVerificationCodeView(APIView):
    """
    این ویو یک شماره موبایل دریافت کرده و یک کد تایید تولید می‌کند.
    """
    def post(self, request, *args, **kwargs):
        phone_number = request.data.get('mobile_number')
        if not phone_number:
            return Response({'detail': 'شماره موبایل الزامی است.'}, status=status.HTTP_400_BAD_REQUEST)

        # تولید یک کد تایید ۵ رقمی
        verification_code = str(random.randint(10000, 99999))

        # === در آینده اینجا کد سرویس پیامکی شما قرار می‌گیرد ===
        # فعلاً طبق درخواست شما، کد را در کنسول سرور چاپ می‌کنیم
        print("="*50)
        print(f"  کد تایید برای شماره {phone_number}: {verification_code}")
        print("="*50)
        # ========================================================

        # در یک پروژه واقعی، باید این کد را در حافظه موقت (Cache) یا دیتابیس ذخیره کنید
        # تا بعداً بتوانید آن را تایید کنید.

        return Response({'message': 'کد تایید ارسال شد.'}, status=status.HTTP_200_OK)