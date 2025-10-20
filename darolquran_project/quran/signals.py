# quran/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Homework, Submission, Notification, CourseRegistration

@receiver(post_save, sender=Homework)
def create_homework_notification(sender, instance, created, **kwargs):
    """
    سیگنالی که پس از ایجاد یک تکلیف جدید، برای تمام دانش‌آموزان دوره اعلان ارسال می‌کند.
    """
    if created:
        # تمام ثبت‌نامی‌های مربوط به دوره این تکلیف را پیدا می‌کنیم
        registrations = CourseRegistration.objects.filter(course=instance.course)
        for reg in registrations:
            Notification.objects.create(
                recipient=reg.user,
                message=f"تکلیف جدیدی برای درس '{instance.course.title}' با عنوان '{instance.title}' ثبت شد."
                # link=f"/homeworks/{instance.id}" # در فرانت‌اند می‌توانید از این لینک استفاده کنید
            )

@receiver(post_save, sender=Submission)
def create_grading_notification(sender, instance, created, **kwargs):
    """
    سیگنالی که پس از نمره‌دهی به یک پاسخ، برای دانش‌آموز مربوطه اعلان ارسال می‌کند.
    """
    # 'created' False است یعنی پاسخ در حال آپدیت شدن است
    if not created and instance.grade and instance.tracker.has_changed('grade'):
        Notification.objects.create(
            recipient=instance.student,
            message=f"پاسخ شما برای تکلیف '{instance.homework.title}' نمره‌دهی شد."
            # link=f"/submissions/{instance.id}" # لینک به صفحه مشاهده نمره
        )