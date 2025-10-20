# quran/admin.py

from django.contrib import admin
from .models import (
    Surah, Ayah, Reciter, FavoriteSurah,
    BookCollection, Book,
    Course, CourseRegistration,
    Competition,
    Conversation, Message,
    Homework, Submission, Attendance
)

class AyahInline(admin.TabularInline):
    model = Ayah
    extra = 1

@admin.register(Surah)
class SurahAdmin(admin.ModelAdmin):
    # اسامی صحیح فیلدها از مدل Surah
    list_display = ('number', 'name', 'translation_farsi', 'revelation_place', 'number_of_ayahs')
    list_filter = ('revelation_place',)
    search_fields = ('name', 'translation_farsi')
    inlines = [AyahInline]

@admin.register(Reciter)
class ReciterAdmin(admin.ModelAdmin):
    list_display = ('id', 'name',)
    search_fields = ('name',)

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    # >>> نکته کلیدی: استفاده از 'instructor' به جای 'teacher'
    list_display = ('title', 'instructor', 'level', 'schedule', 'is_active')
    list_filter = ('is_active', 'instructor', 'level')
    search_fields = ('title', 'description', 'instructor__username')
    list_editable = ('is_active',)

@admin.register(Competition)
class CompetitionAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title',)

@admin.register(Homework)
class HomeworkAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'due_date')
    list_filter = ('course',)
    search_fields = ('title',)

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('student', 'get_submission_type', 'submitted_at')
    list_filter = ('student',)
    search_fields = ('student__username',)

    @admin.display(description='مربوط به')
    def get_submission_type(self, obj):
        if obj.homework:
            return f"تکلیف: {obj.homework.title}"
        # این بخش برای آینده است اگر مسابقات هم Submission داشته باشند
        # if hasattr(obj, 'competition') and obj.competition:
        #      return f"مسابقه: {obj.competition.title}"
        return "N/A"

# ثبت مدل‌های باقی‌مانده
admin.site.register(BookCollection)
admin.site.register(Book)
admin.site.register(CourseRegistration)
admin.site.register(Attendance)
admin.site.register(FavoriteSurah)
admin.site.register(Conversation)
admin.site.register(Message)