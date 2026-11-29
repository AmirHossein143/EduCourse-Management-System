from django.core.exceptions import PermissionDenied


def get_instructor(request):
    """کاربر واردشده را برمی‌گرداند؛ اگر مدرس نباشد، خطای 403 (عدم دسترسی) می‌دهد."""
    user = request.user
    if not user.is_authenticated or not user.is_instructor:
        raise PermissionDenied("این صفحه فقط برای مدرس‌ها است.")
    return user


def get_student(request):
    """کاربر واردشده را برمی‌گرداند؛ اگر دانشجو نباشد، خطای 403 (عدم دسترسی) می‌دهد."""
    user = request.user
    if not user.is_authenticated or not user.is_student:
        raise PermissionDenied("این صفحه فقط برای دانشجوها است.")
    return user
