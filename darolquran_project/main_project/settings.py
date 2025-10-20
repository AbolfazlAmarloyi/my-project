# main_project/settings.py

import os
from pathlib import Path
from decouple import config
from datetime import timedelta

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.0/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY')

# ==============================================================================
#                      ↓↓↓ تنظیمات محیط Production ↓↓↓
# ==============================================================================
# SECURITY WARNING: don't run with debug turned on in production!
# در محیط عملیاتی، این مقدار را حتماً به False تغییر دهید
DEBUG = config('DEBUG', default=True, cast=bool)

# در محیط عملیاتی، آدرس دامنه‌های خود را در اینجا وارد کنید
# مثال: ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
ALLOWED_HOSTS = ['localhost', '127.0.0.1']
# ==============================================================================


# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party apps
    'corsheaders',
    'rest_framework',
    'rest_framework.authtoken',
    'sslserver', # <-- این خط را اضافه کنید
    # === دو خط زیر را اضافه کنید ===
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    # ===============================

    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'dj_rest_auth',
    'dj_rest_auth.registration',

    # Your apps
    'quran.apps.QuranConfig',
    'accounts.apps.AccountsConfig',
    'teachers.apps.TeachersConfig',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware', 

    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    
    # CommonMiddleware باید بعد از CorsMiddleware باشد.
    'django.middleware.common.CommonMiddleware',

    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    "allauth.account.middleware.AccountMiddleware",
]

ROOT_URLCONF = 'main_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'main_project.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'fa-ir'
TIME_ZONE = 'Asia/Tehran'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# CORS Settings
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://localhost:5173",
    "https://127.0.0.1:5173",
]

# This setting is crucial for allowing cookies to be sent across origins.
CORS_ALLOW_CREDENTIALS = True

# CSRF Settings
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:5173",
    "https://127.0.0.1:5173",
    "http://127.0.0.1:5173",
]

# ==============================================================================
#                      ↓↓↓ تنظیمات امنیتی کوکی‌ها ↓↓↓
# ==============================================================================
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SAMESITE = 'None'
SESSION_COOKIE_SAMESITE = 'None'

# === این دو خط جدید را برای رفع هشدار Partitioned اضافه کنید ===
SESSION_COOKIE_PARTITIONED = True
CSRF_COOKIE_PARTITIONED = True
# ===============================================================

CSRF_COOKIE_HTTPONLY = False
SESSION_COOKIE_HTTPONLY = True
# ==============================================================================


# ==============================================================================
#        ↓↓↓ تنظیمات جدید DRF و JWT برای استفاده از کوکی HttpOnly ↓↓↓
# ==============================================================================
REST_FRAMEWORK = {
    'DEFAULT_FILTER_BACKENDS': [
        'rest_framework.filters.OrderingFilter'
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 120,
    
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'dj_rest_auth.jwt_auth.JWTCookieAuthentication',
    ),
}

# تنظیمات اصلی برای فعال‌سازی JWT مبتنی بر کوکی
REST_AUTH = {
    'USE_JWT': True,
    'JWT_AUTH_HTTPONLY': True,
    'JWT_AUTH_COOKIE': 'darolquran-auth-cookie',
    'JWT_AUTH_REFRESH_COOKIE': 'darolquran-refresh-cookie',
    'JWT_AUTH_SAMESITE': 'None',
    'JWT_AUTH_SECURE': True, # برای کار با HTTPS الزامی است

    # سریالایزرهای سفارشی شما
    'USER_DETAILS_SERIALIZER': 'accounts.serializers.UserDetailsSerializer',
    # --- اطمینان حاصل کنید که این خط بدون هیچ اشتباه تایپی وجود دارد ---
    'REGISTER_SERIALIZER': 'accounts.serializers.CustomRegisterSerializer',
}



SIMPLE_JWT = {
    # زمان اعتبار توکن دسترسی (Access Token)
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1),

    # زمان اعتبار توکن تازه‌سازی (Refresh Token)
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': False,

    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUDIENCE': None,
    'ISSUER': None,

    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',

    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',

    'JTI_CLAIM': 'jti',

    'SLIDING_TOKEN_REFRESH_EXP_CLAIM': 'refresh_exp',
    'SLIDING_TOKEN_LIFETIME': timedelta(minutes=5),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=1),
}

# ==============================================================================


# --- Authentication Settings ---
AUTH_USER_MODEL = 'accounts.CustomUser'

# main_project/settings.py


# ==============================================================================
#        ↓↓↓ تنظیمات به‌روز شده Django-Allauth برای امنیت بیشتر ↓↓↓
# ==============================================================================
# +++ این دو خط جدید را اضافه کن +++
# مشخص می‌کنه که کاربر با نام کاربری یا ایمیل می‌تونه وارد بشه
ACCOUNT_LOGIN_METHODS = ['username', 'email']

# مشخص می‌کنه که فیلدهای نام کاربری و ایمیل در فرم ثبت‌نام اجباری هستن
# ستاره (*) به معنی اجباری بودن فیلد است
ACCOUNT_SIGNUP_FIELDS = ['username*', 'email*']
# ------------------------------------


# این تنظیمات رو مثل قبل نگه دار
ACCOUNT_UNIQUE_EMAIL = True
# در محیط توسعه، این مقدار را برای تست راحت‌تر روی 'none' قرار می‌دهیم
ACCOUNT_EMAIL_VERIFICATION = 'none'
# ===============================================================================
# Authentication backends
AUTHENTICATION_BACKENDS = (
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
)

ACCOUNT_ADAPTER = 'accounts.adapter.CustomAccountAdapter'