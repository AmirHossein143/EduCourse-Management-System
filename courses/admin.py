from django.contrib import admin
from django.contrib.auth import get_user_model

from .models import Category, Course, Lesson


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    # فهرست انتخاب مدرس را از Manager کاربر می‌گیرد تا فقط مدرس‌ها نمایش داده شوند.
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "instructor":
            kwargs["queryset"] = get_user_model().objects.instructors()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


admin.site.register(Category)
admin.site.register(Lesson)
