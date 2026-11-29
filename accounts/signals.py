import logging

from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver


logger = logging.getLogger(__name__)


@receiver(user_logged_in)
def log_login(sender, request, user, **kwargs):
    # ورود موفق را با شناسه کاربر ثبت می‌کند تا زمان ورود مشخص باشد.
    logger.info("Login succeeded: user_id=%s", user.pk)


@receiver(user_login_failed)
def log_failed_login(sender, **kwargs):
    # تلاش ناموفق را برای پیگیری ثبت می‌کند و داده‌های فرم ورود را نمی‌خواند.
    logger.warning("Login failed")


@receiver(user_logged_out)
def log_logout(sender, request, user, **kwargs):
    # خروج کاربر واردشده را با شناسه او ثبت می‌کند تا زمان خروج مشخص باشد.
    if user is not None:
        logger.info("Logout: user_id=%s", user.pk)
