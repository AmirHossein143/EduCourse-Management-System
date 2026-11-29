from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class CourseUserManager(UserManager):
    # مدرس‌ها را برای انتخاب مدرس دوره در پنل مدیریت جدا می‌کند.
    def instructors(self):
        return self.filter(role="instructor")

    # دانشجوها را برای انتخاب دانشجوی ثبت‌نام در پنل مدیریت جدا می‌کند.
    def students(self):
        return self.filter(role="student")


class User(AbstractUser):
    """مدل کاربر اختصاصی پروژه.

    از AbstractUser ارث می‌برد، پس نام کاربری، نام، نام خانوادگی، ایمیل، رمز هش‌شده
    و مجوزهای Django را دارد. فیلدهای نقش، شماره تماس و توضیحات مستقیماً به همین مدل
    اضافه شده‌اند و جدول جداگانه‌ای برای پروفایل لازم نیست.
    """

    ROLE_CHOICES = [
        ("instructor", "مدرس"),
        ("student", "دانشجو"),
    ]

    # نقش برای مدیر سایت (ساخته‌شده با createsuperuser) خالی می‌ماند؛
    # در فرم ثبت‌نام سایت انتخاب نقش اجباری است.
    role = models.CharField("نقش", max_length=10, choices=ROLE_CHOICES, blank=True)
    phone = models.CharField("شماره تماس", max_length=15, blank=True)
    bio = models.TextField("درباره من", blank=True)

    objects = CourseUserManager()

    class Meta(AbstractUser.Meta):
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"

    def __str__(self):
        if self.role:
            return f"{self.username} - {self.get_role_display()}"
        return self.username

    @property
    def is_instructor(self):
        return self.role == "instructor"

    @property
    def is_student(self):
        return self.role == "student"
