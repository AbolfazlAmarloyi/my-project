# main_project/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # === شروع اصلاحات ===
    # ما به جای یک include کلی، آدرس‌ها را به دو بخش تقسیم می‌کنیم
    # این باعث می‌شود جنگو در تشخیص مسیرها دچار ابهام نشود.

    # ۱. آدرس‌های اصلی احراز هویت (ورود، خروج، اطلاعات کاربر و ...)
    path('api/v1/auth/', include('dj_rest_auth.urls')),

    # ۲. آدرس‌های مربوط به ثبت‌نام
    path('api/v1/auth/registration/', include('dj_rest_auth.registration.urls')),
    # === پایان اصلاحات ===

    # آدرس‌های اپلیکیشن‌های شما
    path('api/v1/quran/', include('quran.urls')),
    path('api/v1/teachers/', include('teachers.urls')),
    path('api/v1/accounts/', include('accounts.urls')),
]

# این بخش برای نمایش فایل‌های مدیا در حالت توسعه است
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)