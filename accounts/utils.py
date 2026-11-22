from django.core.exceptions import PermissionDenied

from .models import Profile


def get_profile(user):
    """پروفایل کاربر را برمی‌گرداند؛ اگر کاربر وارد نشده یا پروفایل ندارد None است."""
    if not user.is_authenticated:
        return None
    try:
        return user.profile
    except Profile.DoesNotExist:
        return None


def get_instructor_profile(request):
    """اگر کاربر مدرس نباشد، خطای 403 (عدم دسترسی) برمی‌گرداند."""
    profile = get_profile(request.user)
    if profile is None or not profile.is_instructor:
        raise PermissionDenied("این صفحه فقط برای مدرس‌ها است.")
    return profile


def get_student_profile(request):
    """اگر کاربر دانشجو نباشد، خطای 403 (عدم دسترسی) برمی‌گرداند."""
    profile = get_profile(request.user)
    if profile is None or not profile.is_student:
        raise PermissionDenied("این صفحه فقط برای دانشجوها است.")
    return profile
