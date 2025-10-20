# teachers/views.py

from django.shortcuts import get_object_or_404
from rest_framework import generics, views, status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from quran.permissions import IsTeacher
from quran.models import *
from .serializers import *
from django.utils import timezone
class CourseSessionListCreateView(generics.ListCreateAPIView):
    """
    ویو برای لیست کردن و ایجاد جلسات برای یک دوره خاص توسط استاد
    URL: /api/teacher/courses/<int:course_id>/sessions/
    """
    serializer_class = CourseSessionSerializer
    permission_classes = [IsAuthenticated, IsTeacher]

    def get_queryset(self):
        course_id = self.kwargs['course_id']
        # استاد فقط به جلسات دوره‌های خودش دسترسی دارد
        return CourseSession.objects.filter(
            course_id=course_id,
            course__instructor=self.request.user
        )

    def perform_create(self, serializer):
        course_id = self.kwargs['course_id']
        course = get_object_or_404(Course, id=course_id, instructor=self.request.user)
        serializer.save(course=course)


class SessionAttendanceView(views.APIView):
    """
    ویو اصلی برای مدیریت حضور و غیاب یک جلسه
    GET: لیست دانش‌آموزان و وضعیت حضور و غیاب آنها را برمی‌گرداند
    POST: وضعیت حضور و غیاب دانش‌آموزان را به صورت دسته‌ای ثبت/آپدیت می‌کند
    URL: /api/teacher/sessions/<int:session_id>/attendance/
    """
    permission_classes = [IsAuthenticated, IsTeacher]

    def get(self, request, *args, **kwargs):
        session_id = self.kwargs['session_id']
        session = get_object_or_404(CourseSession, id=session_id, course__instructor=request.user)
        
        # تمام ثبت‌نامی‌های این دوره را می‌گیریم
        registrations = session.course.registrations.all().select_related('user')
        
        # برای هر ثبت‌نام، رکورد حضور و غیاب متناظر را پیدا می‌کنیم
        attendances = Attendance.objects.filter(session=session).in_bulk(field_name='registration_id')

        result = []
        for reg in registrations:
            attendance_record = attendances.get(reg.id)
            result.append({
                'registration': reg,
                'attendance': attendance_record,
            })
            
        serializer = SessionAttendanceSerializer(result, many=True)
        return Response(serializer.data)

    def post(self, request, *args, **kwargs):
        session_id = self.kwargs['session_id']
        session = get_object_or_404(CourseSession, id=session_id, course__instructor=request.user)
        
        attendances_data = request.data.get('attendances', [])
        serializer = AttendanceSerializer(data=attendances_data, many=True)
        if serializer.is_valid():
            
            validated_data = serializer.validated_data
            registration_ids = [item['registration'].id for item in validated_data]
            
            # اطمینان از اینکه دانش‌آموزان متعلق به همین دوره هستند
            valid_registrations = CourseRegistration.objects.filter(
                id__in=registration_ids,
                course=session.course
            ).values_list('id', flat=True)

            attendance_objects_to_update = []
            attendance_objects_to_create = []
            
            existing_attendances = Attendance.objects.filter(
                session=session,
                registration_id__in=valid_registrations
            ).in_bulk(field_name='registration_id')

            for data in validated_data:
                reg_id = data['registration'].id
                if reg_id not in valid_registrations:
                    continue # از داده‌های نامعتبر رد می‌شویم

                if reg_id in existing_attendances:
                    # Update
                    att_obj = existing_attendances[reg_id]
                    att_obj.status = data['status']
                    att_obj.notes = data.get('notes', att_obj.notes)
                    attendance_objects_to_update.append(att_obj)
                else:
                    # Create
                    attendance_objects_to_create.append(
                        Attendance(
                            session=session,
                            registration_id=reg_id,
                            status=data['status'],
                            notes=data.get('notes', '')
                        )
                    )
            
            if attendance_objects_to_create:
                Attendance.objects.bulk_create(attendance_objects_to_create)
            
            if attendance_objects_to_update:
                Attendance.objects.bulk_update(attendance_objects_to_update, ['status', 'notes'])

            return Response({"status": "حضور و غیاب با موفقیت ثبت شد"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ↓↓↓ ویوست برای مدیریت کامل تکالیف توسط استاد (CRUD) ↓↓↓
class HomeworkViewSet(viewsets.ModelViewSet):
    """
    استاد می‌تواند برای دوره‌های خودش تکلیف ایجاد، مشاهده، ویرایش و حذف کند.
    URL: /api/teacher/courses/<course_id>/homeworks/
    """
    serializer_class = HomeworkSerializer
    permission_classes = [IsAuthenticated, IsTeacher]

    def get_queryset(self):
        course_id = self.kwargs.get('course_id')
        return Homework.objects.filter(
            course_id=course_id,
            course__instructor=self.request.user
        )

    def perform_create(self, serializer):
        course_id = self.kwargs.get('course_id')
        course = get_object_or_404(Course, id=course_id, instructor=self.request.user)
        serializer.save(course=course)


# ↓↓↓ ویوست برای مشاهده و نمره‌دهی به پاسخ‌ها ↓↓↓
class SubmissionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    استاد می‌تواند لیست پاسخ‌های ارسالی برای یک تکلیف را ببیند و به آن‌ها نمره دهد.
    URL: /api/teacher/homeworks/<homework_id>/submissions/
    """
    permission_classes = [IsAuthenticated, IsTeacher]
    
    def get_queryset(self):
        homework_id = self.kwargs.get('homework_id')
        # استاد فقط به پاسخ‌های تکالیف دوره‌های خودش دسترسی دارد
        return Submission.objects.filter(
            homework_id=homework_id,
            homework__course__instructor=self.request.user
        )

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return SubmissionDetailSerializer
        return SubmissionListSerializer
    
    # اکشن سفارشی برای نمره‌دهی
    def grade(self, request, *args, **kwargs):
        submission = self.get_object()
        grade = request.data.get('grade')
        feedback = request.data.get('feedback')

        if grade is None:
            return Response({"error": "فیلد نمره الزامی است."}, status=status.HTTP_400_BAD_REQUEST)

        submission.grade = grade
        submission.feedback = feedback
        submission.graded_at = timezone.now()
        submission.save()
        
        serializer = SubmissionDetailSerializer(submission)
        return Response(serializer.data)