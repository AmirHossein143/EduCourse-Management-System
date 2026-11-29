from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


# از پنل آماده کاربر Django استفاده می‌کنیم و فقط فیلدهای جدید را به آن اضافه می‌کنیم.
class CustomUserAdmin(UserAdmin):
    # فرم ویرایش کاربر
    fieldsets = UserAdmin.fieldsets + (
        ("اطلاعات آموزشی", {"fields": ("role", "phone", "bio")}),
    )
    # فرم ساخت کاربر جدید
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("اطلاعات آموزشی", {"fields": ("role", "phone")}),
    )
    list_display = ["username", "first_name", "last_name", "email", "role", "is_staff"]
    list_filter = ["role", "is_staff"]


admin.site.register(User, CustomUserAdmin)
