from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from courses.models import Course


class EnrollmentQuerySet(models.QuerySet):
    # ثبت‌نام‌های یک دانشجو را برای فهرست دوره‌ها و بررسی ثبت‌نام قبلی جدا می‌کند.
    def for_student(self, student):
        return self.filter(student=student)

    # ثبت‌نام‌های یک دوره را برای فهرست دانشجوها و بررسی ثبت‌نام قبلی جدا می‌کند.
    def for_course(self, course):
        return self.filter(course=course)


class Enrollment(models.Model):
    objects = EnrollmentQuerySet.as_manager()

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="enrollments",
        limit_choices_to={"role": "student"},
        verbose_name="دانشجو",
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="enrollments",
        verbose_name="دوره",
    )
    enrolled_at = models.DateTimeField("زمان ثبت‌نام", auto_now_add=True)
    # تا زمانی که مدرس نمره‌ای ثبت نکرده، مقدار این فیلد خالی است.
    grade = models.DecimalField(
        "نمره",
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
    )
    evaluation = models.TextField("ارزیابی مدرس", blank=True)

    class Meta:
        verbose_name = "ثبت‌نام"
        verbose_name_plural = "ثبت‌نام‌ها"
        unique_together = [("student", "course")]

    def __str__(self):
        return f"{self.student.username} - {self.course.title}"
