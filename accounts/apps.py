from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"
    verbose_name = "حساب‌های کاربری"

    def ready(self):
        # هنگام شروع Django، گیرنده‌های سیگنال ورود و خروج را برای ثبت رویدادها فعال می‌کند.
        from . import signals
