from django.contrib import admin
from django.contrib.auth import get_user_model

from .models import Enrollment


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    # فهرست انتخاب دانشجو را از Manager کاربر می‌گیرد تا فقط دانشجوها نمایش داده شوند.
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "student":
            kwargs["queryset"] = get_user_model().objects.students()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
