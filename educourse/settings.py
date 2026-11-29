import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.getenv("DJANGO_DEBUG", "False") == "True"
ALLOWED_HOSTS = os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts.apps.AccountsConfig",
    "courses.apps.CoursesConfig",
    "enrollments.apps.EnrollmentsConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# مدل کاربر اختصاصی پروژه (AbstractUser) به‌جای User آماده Django
AUTH_USER_MODEL = "accounts.User"

ROOT_URLCONF = "educourse.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # پوشه templates اصلی پروژه برای base.html و صفحه‌های خطا
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "educourse.wsgi.application"
ASGI_APPLICATION = "educourse.asgi.application"

# اطلاعات اتصال از فایل محلی .env خوانده می‌شود.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME", "educourse"),
        "USER": os.getenv("DB_USER", "educourse"),
        "PASSWORD": os.environ["DB_PASSWORD"],
        "HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "fa"
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

# مسیرهای ورود و خروج کاربر
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

# Django داده‌های session را در دیتابیس نگه می‌دارد تا شناسه دوره‌ها روی سرور بماند.
SESSION_ENGINE = "django.contrib.sessions.backends.db"
# شناسه session دو هفته در مرورگر معتبر است و جاوااسکریپت به آن دسترسی ندارد.
SESSION_COOKIE_AGE = 14 * 24 * 60 * 60
SESSION_COOKIE_HTTPONLY = True
# Lax ارسال cookie نشست را در درخواست‌های میان‌سایتی محدود می‌کند.
SESSION_COOKIE_SAMESITE = "Lax"

# پوشه log را کنار manage.py می‌سازد تا در Docker هم روی پوشه پروژه نوشته شود.
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# رویدادهای اپ‌ها در ترمینال و فایل ثبت می‌شوند تا هم‌زمان دیده و بعداً بررسی شوند.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "{asctime} {levelname} {name} {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
        "file": {
            "class": "logging.FileHandler",
            "filename": LOG_DIR / "educourse.log",
            "encoding": "utf-8",
            "formatter": "simple",
        },
    },
    "loggers": {
        "accounts": {"handlers": ["console", "file"], "level": "INFO", "propagate": False},
        "courses": {"handlers": ["console", "file"], "level": "INFO", "propagate": False},
        "enrollments": {"handlers": ["console", "file"], "level": "INFO", "propagate": False},
        # Django خطاهای دسترسی (۴۰۳) و رد درخواست‌های CSRF را خودش گزارش می‌کند.
        "django.request": {"handlers": ["console", "file"], "level": "WARNING", "propagate": False},
        "django.security.csrf": {"handlers": ["console", "file"], "level": "WARNING", "propagate": False},
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
