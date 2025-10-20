# quran/models.py

from django.db import models
from django.conf import settings
from .utils import clean_arabic_text
from model_utils import FieldTracker
# =================================================================
# مدل سوره
# =================================================================
class Surah(models.Model):
    REVELATION_PLACES = (
        ('Meccan', 'مکی'),
        ('Medinan', 'مدنی'),
    )
    
    number = models.PositiveSmallIntegerField(unique=True, verbose_name="شماره سوره")
    name = models.CharField(max_length=100, verbose_name="نام سوره (به عربی)")
    name_clean = models.CharField(max_length=100, verbose_name="نام سوره (بدون اعراب)")
    translation_farsi = models.CharField(max_length=100, verbose_name="ترجمه نام سوره")
    revelation_place = models.CharField(max_length=10, choices=REVELATION_PLACES, verbose_name="محل نزول")
    revelation_order = models.PositiveSmallIntegerField(verbose_name="ترتیب نزول", null=True, blank=True)
    
    # این فیلد بسیار مهم است و باید وجود داشته باشد
    number_of_ayahs = models.PositiveSmallIntegerField(verbose_name="تعداد آیات", default=0)
    
    juz_info = models.CharField(max_length=20, verbose_name="اطلاعات جزء", blank=True)
    description = models.TextField(verbose_name="توضیحات سوره", blank=True, null=True)

    class Meta:
        ordering = ['number']
        verbose_name = "سوره"
        verbose_name_plural = "سوره‌ها"

    def __str__(self):
        return f"{self.number}. {self.name}"

# =================================================================
# مدل آیه (بدون تغییر)
# =================================================================
class Ayah(models.Model):
    surah = models.ForeignKey(Surah, on_delete=models.CASCADE, related_name='ayahs', verbose_name="سوره")
    number_in_surah = models.PositiveSmallIntegerField(verbose_name="شماره آیه در سوره")
    number_absolute = models.PositiveIntegerField(unique=True, null=True, blank=True, verbose_name="شماره مطلق آیه")
    text_arabic = models.TextField(verbose_name="متن عربی")
    text_arabic_clean = models.TextField(verbose_name="متن عربی (بدون اعراب برای جستجو)", editable=False)
    text_farsi = models.TextField(verbose_name="ترجمه فارسی")
    
    # این فیلد باید به مدل اضافه شود
    juz_number = models.PositiveSmallIntegerField(verbose_name="شماره جزء", null=True, blank=True)

    class Meta:
        ordering = ['number_absolute']
        verbose_name = "آیه"
        verbose_name_plural = "آیات"
        constraints = [
            models.UniqueConstraint(fields=['surah', 'number_in_surah'], name='unique_ayah_in_surah')
        ]

# ... بقیه مدل‌ها (Reciter, AudioFile, FavoriteSurah) بدون تغییر باقی می‌مانند ...
# =================================================================
# مدل قاری
# =================================================================
class Reciter(models.Model):
    name = models.CharField(max_length=200, verbose_name="نام قاری")
    photo = models.ImageField(upload_to='reciter_photos/', blank=True, null=True, verbose_name="عکس قاری")
    style = models.CharField(max_length=100, blank=True, null=True, verbose_name="سبک تلاوت (مثلا: تحقیق، ترتیل)") # <-- نکته ۲: فیلد تکراری حذف شد
    bio = models.TextField(blank=True, null=True, verbose_name="زندگی‌نامه کوتاه")

    class Meta:
        verbose_name = "قاری"
        verbose_name_plural = "قاریان"

    def __str__(self):
        return self.name

# =================================================================
# مدل فایل صوتی
# =================================================================
class AudioFile(models.Model):
    ayah = models.ForeignKey(Ayah, on_delete=models.CASCADE, related_name='audio_files', verbose_name="آیه")
    reciter = models.ForeignKey(Reciter, on_delete=models.CASCADE, related_name='audio_files', verbose_name="قاری")
    audio_file = models.FileField(upload_to='audio/', verbose_name="فایل صوتی")

    class Meta:
        verbose_name = "فایل صوتی"
        verbose_name_plural = "فایل‌های صوتی"
        unique_together = ('ayah', 'reciter')

    def __str__(self):
        return f"آیه {self.ayah.number_in_surah} سوره {self.ayah.surah.name} - قاری: {self.reciter.name}"

# =================================================================
# مدل سوره‌های مورد علاقه (نسخه نهایی و ۱۰۰٪ صحیح)
# =================================================================
class FavoriteSurah(models.Model):
    # <-- نکته ۳: اتصال صحیح به مدل کاربر فعال پروژه
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorite_surahs', verbose_name="کاربر")
    surah = models.ForeignKey(Surah, on_delete=models.CASCADE, related_name='favorited_by', verbose_name="سوره")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان ایجاد")

    class Meta:
        unique_together = ('user', 'surah')
        verbose_name = "سوره مورد علاقه"
        verbose_name_plural = "سوره‌های مورد علاقه"

    def __str__(self):
        return f"{self.user.username} - {self.surah.name}"


class BookCollection(models.Model):
    title = models.CharField(max_length=200, verbose_name="عنوان مجموعه")
    description = models.TextField(blank=True, null=True, verbose_name="توضیحات")
    cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True, verbose_name="عکس جلد مجموعه")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "مجموعه کتاب"
        verbose_name_plural = "مجموعه‌های کتاب"

class Book(models.Model):
    collection = models.ForeignKey(BookCollection, related_name='books', on_delete=models.CASCADE, verbose_name="مجموعه")
    title = models.CharField(max_length=200, verbose_name="عنوان کتاب (مثلا: جلد اول)")
    file = models.FileField(upload_to='books/', verbose_name="فایل کتاب (PDF)")
    cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True, verbose_name="عکس جلد کتاب")

    def __str__(self):
        return f"{self.collection.title} - {self.title}"

    class Meta:
        verbose_name = "کتاب"
        verbose_name_plural = "کتاب‌ها"


class Course(models.Model):
    LEVEL_CHOICES = (
        ('beginner', 'مقدماتی'),
        ('intermediate', 'متوسط'),
        ('advanced', 'پیشرفته'),
    )
    title = models.CharField(max_length=200, verbose_name="عنوان دوره")
    description = models.TextField(verbose_name="توضیحات دوره")
    
    # === این بخش کلیدی اصلاح شده است ===
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='courses_taught',
        limit_choices_to={'role': 'teacher'},
        verbose_name="استاد"
    )

    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner', verbose_name="سطح دوره")
    schedule = models.CharField(max_length=255, verbose_name="برنامه کلاسی (مثلا: شنبه‌ها و دوشنبه‌ها، ساعت ۱۸ تا ۲۰)")
    is_active = models.BooleanField(default=True, verbose_name="دوره فعال است؟")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "دوره آموزشی"
        verbose_name_plural = "دوره‌های آموزشی"
        ordering = ['-created_at']

class CourseRegistration(models.Model):
    # فیلدهای اصلی اتصال
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='course_registrations', verbose_name="کاربر")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='registrations', verbose_name="دوره انتخابی")
    
    # فیلدهای جدید بر اساس درخواست شما
    full_name = models.CharField(max_length=150, verbose_name="نام و نام خانوادگی")
    national_id = models.CharField(max_length=10, verbose_name="کد ملی")
    birth_date_shamsi = models.CharField(max_length=10, verbose_name="تاریخ تولد (شمسی)", help_text="مثال: ۱۳۷۵/۰۵/۱۴")
    mobile_number = models.CharField(max_length=13, verbose_name="شماره تماس همراه", help_text="مثال: +989123456789")
    father_name = models.CharField(max_length=150, verbose_name="نام پدر")
    current_level = models.CharField(max_length=100, verbose_name="سطح فعلی", help_text="مثال: حفظ جز ۳۰، روخوانی کامل")

    # فیلد زمان ثبت‌نام
    registration_date = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت‌نام")

    def __str__(self):
        return f"{self.full_name} - {self.course.title}"

    class Meta:
        verbose_name = "ثبت‌نام دوره"
        verbose_name_plural = "ثبت‌نام‌های دوره‌ها"
        # هر کاربر فقط یک بار می‌تواند در یک دوره ثبت‌نام کند
        unique_together = ('user', 'course')


class Competition(models.Model):
    title = models.CharField(max_length=255, verbose_name="عنوان مسابقه")
    description = models.TextField(verbose_name="توضیحات")
    start_date = models.DateTimeField(verbose_name="تاریخ شروع")
    end_date = models.DateTimeField(verbose_name="تاریخ پایان")
    is_active = models.BooleanField(default=True, verbose_name="فعال است؟")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "مسابقه"
        verbose_name_plural = "مسابقات"
        ordering = ['-start_date']

class Question(models.Model):
    competition = models.ForeignKey(Competition, related_name='questions', on_delete=models.CASCADE, verbose_name="مسابقه")
    text = models.TextField(verbose_name="متن سوال")
    order = models.PositiveSmallIntegerField(default=0, verbose_name="ترتیب نمایش")

    def __str__(self):
        return f"سوال {self.order}: {self.text[:50]}..."

    class Meta:
        verbose_name = "سوال"
        verbose_name_plural = "سوالات"
        ordering = ['order']

class Choice(models.Model):
    question = models.ForeignKey(Question, related_name='choices', on_delete=models.CASCADE, verbose_name="سوال")
    text = models.CharField(max_length=255, verbose_name="متن گزینه")
    is_correct = models.BooleanField(default=False, verbose_name="آیا این گزینه صحیح است؟")

    def __str__(self):
        return self.text

    class Meta:
        verbose_name = "گزینه"
        verbose_name_plural = "گزینه‌ها"

class UserCompetitionResult(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='competition_results')
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name='results')
    score = models.PositiveSmallIntegerField(verbose_name="امتیاز کسب شده")
    total_questions = models.PositiveSmallIntegerField(verbose_name="تعداد کل سوالات")
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"نتیجه {self.user.username} در {self.competition.title}"

    class Meta:
        verbose_name = "نتیجه کاربر در مسابقه"
        verbose_name_plural = "نتایج کاربران در مسابقات"
        unique_together = ('user', 'competition')


class Conversation(models.Model):
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='conversations', verbose_name="شرکت‌کنندگان")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"گفتگو بین {', '.join([user.username for user in self.participants.all()])}"

    class Meta:
        verbose_name = "رشته گفتگو"
        verbose_name_plural = "رشته‌های گفتگو"

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, related_name='messages', on_delete=models.CASCADE, verbose_name="رشته گفتگو")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages', verbose_name="فرستنده")
    text = models.TextField(verbose_name="متن پیام")
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False, verbose_name="خوانده شده؟")

    def __str__(self):
        return f"پیام از {self.sender.username} در {self.sent_at.strftime('%Y-%m-%d %H:%M')}"

    class Meta:
        verbose_name = "پیام"
        verbose_name_plural = "پیام‌ها"
        ordering = ['sent_at']


    title = models.CharField(max_length=200, verbose_name="عنوان تکلیف")
    description = models.TextField(blank=True, null=True, verbose_name="توضیحات دانش‌آموز")

    STATUS_CHOICES = (
        ('submitted', 'ارسال شده'),
        ('read', 'خوانده شده'),
    )

    # این فیلد فایل ارسالی (عکس، فیلم یا صوت) را ذخیره می‌کند
    submission_file = models.FileField(upload_to='homework_submissions/', verbose_name="فایل ارسالی")

    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان ارسال")

    # بخش مربوط به استاد
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='submitted', verbose_name="وضعیت")
    feedback = models.TextField(blank=True, null=True, verbose_name="بازخورد استاد")
    grade = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="نمره")
    checked_at = models.DateTimeField(null=True, blank=True, verbose_name="زمان بررسی")

    def __str__(self):
        return f"تکلیف برای {self.course_registration.full_name} در دوره {self.course_registration.course.title}"

    class Meta:
        verbose_name = "تکلیف"
        verbose_name_plural = "تکالیف"
        ordering = ['-submitted_at']


class CourseSession(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='sessions', verbose_name="دوره")
    title = models.CharField(max_length=200, verbose_name="عنوان جلسه")
    session_date = models.DateTimeField(verbose_name="تاریخ و زمان جلسه")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "جلسه دوره"
        verbose_name_plural = "جلسات دوره‌ها"
        ordering = ['session_date']

    def __str__(self):
        return f"{self.course.title} - {self.title}"


# ↓↓↓ مدل جدید برای ثبت حضور و غیاب ↓↓↓
class Attendance(models.Model):
    STATUS_CHOICES = (
        ('present', 'حاضر'),
        ('absent', 'غایب'),
        ('late', 'تاخیر'),
    )
    session = models.ForeignKey(CourseSession, on_delete=models.CASCADE, related_name='attendances', verbose_name="جلسه")
    # به جای دانش‌آموز، به ثبت‌نام او در دوره وصل می‌شویم
    registration = models.ForeignKey(CourseRegistration, on_delete=models.CASCADE, related_name='attendances', verbose_name="ثبت‌نام قرآن‌آموز")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='absent', verbose_name="وضعیت")
    notes = models.TextField(blank=True, null=True, verbose_name="یادداشت استاد")
    
    class Meta:
        verbose_name = "حضور و غیاب"
        verbose_name_plural = "حضور و غیاب‌ها"
        # هر دانش‌آموز در هر جلسه فقط یک رکورد حضور و غیاب دارد
        unique_together = ('session', 'registration')

    def __str__(self):
        return f"{self.registration.user.get_full_name()} in {self.session.title}: {self.get_status_display()}"

class Homework(models.Model):
    course = models.ForeignKey(
        Course, 
        on_delete=models.CASCADE, 
        related_name='homeworks', 
        verbose_name="دوره",
        null=True,  # <-- این خط را اضافه کنید
        blank=True  # <-- این خط را اضافه کنید
    )
    title = models.CharField(max_length=200, verbose_name="عنوان تکلیف")
    description = models.TextField(verbose_name="توضیحات")
    attachment = models.FileField(upload_to='homeworks/attachments/', blank=True, null=True, verbose_name="فایل پیوست")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    due_date = models.DateTimeField(verbose_name="مهلت ارسال")

    class Meta:
        verbose_name = "تکلیف"
        verbose_name_plural = "تکالیف"
        ordering = ['-due_date']

    def __str__(self):
        return self.title


# ↓↓↓ مدل جدید برای پاسخ‌های ارسالی دانش‌آموزان ↓↓↓
class Submission(models.Model):
    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name='submissions', verbose_name="تکلیف")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submissions', verbose_name="قرآن‌آموز")
    
    # اطمینان از اینکه دانش‌آموز به دوره تکلیف تعلق دارد
    course_registration = models.ForeignKey(CourseRegistration, on_delete=models.CASCADE, related_name='submissions', verbose_name="ثبت‌نام در دوره")
    
    content = models.TextField(blank=True, verbose_name="متن پاسخ")
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ارسال")
    # بخش مربوط به نمره و بازخورد استاد
    grade = models.CharField(max_length=100, blank=True, null=True, verbose_name="نمره")
    tracker = FieldTracker(fields=['grade']) 
    feedback = models.TextField(blank=True, null=True, verbose_name="بازخورد استاد")
    graded_at = models.DateTimeField(blank=True, null=True, verbose_name="تاریخ نمره‌دهی")

    class Meta:
        verbose_name = "پاسخ ارسالی"
        verbose_name_plural = "پاسخ‌های ارسالی"
        # هر دانش‌آموز برای هر تکلیف فقط یک پاسخ می‌تواند ارسال کند
        unique_together = ('homework', 'student')

    def __str__(self):
        return f"پاسخ {self.student.get_full_name()} برای {self.homework.title}"

# ↓↓↓ مدل جدید برای سیستم اعلانات ↓↓↓
class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications', verbose_name="گیرنده")
    message = models.CharField(max_length=255, verbose_name="متن اعلان")
    is_read = models.BooleanField(default=False, verbose_name="خوانده شده")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    # یک فیلد برای لینک دادن به صفحه مربوطه (مثلا صفحه تکلیف)
    link = models.URLField(blank=True, null=True, verbose_name="لینک")

    class Meta:
        verbose_name = "اعلان"
        verbose_name_plural = "اعلانات"
        ordering = ['-created_at']

    def __str__(self):
        return f"اعلان برای {self.recipient.username}: {self.message[:30]}"