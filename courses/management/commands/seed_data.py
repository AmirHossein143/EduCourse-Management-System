import logging
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from courses.models import Category, Course, Lesson
from enrollments.models import Enrollment


User = get_user_model()
logger = logging.getLogger(__name__)


# رمز همه کاربرهای آزمایشی؛ فقط برای اجرای محلی پروژه است.
TEST_PASSWORD = "educourse1234"


class Command(BaseCommand):
    # ورود داده‌های آزمایشی: موضوع، مدرس، دانشجو، دوره، جلسه و ثبت‌نام
    # پیام‌های خروجی انگلیسی هستند تا در ترمینال‌های ویندوز بدون مشکل نمایش داده شوند.
    help = "Load test data: categories, instructors, students, courses, lessons and enrollments"

    def make_user(self, username, first_name, last_name, role):
        return User.objects.create_user(
            username=username,
            password=TEST_PASSWORD,
            first_name=first_name,
            last_name=last_name,
            email=f"{username}@example.com",
            role=role,
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if User.objects.filter(username="teacher1").exists():
            # اجرای تکراری را ثبت می‌کند تا مشخص باشد چرا داده‌ای اضافه نشد.
            logger.info("Seed data skipped: test data already exists")
            self.stdout.write("Test data already exists; nothing was added.")
            return

        # موضوع‌ها
        programming = Category.objects.create(name="برنامه‌نویسی", description="زبان‌ها و فریم‌ورک‌های برنامه‌نویسی")
        database = Category.objects.create(name="پایگاه داده", description="طراحی و کار با پایگاه داده")
        design = Category.objects.create(name="طراحی وب", description="HTML، CSS و طراحی رابط کاربری")

        # کاربرها
        teacher1 = self.make_user("teacher1", "سارا", "احمدی", "instructor")
        teacher2 = self.make_user("teacher2", "علی", "رضایی", "instructor")
        student1 = self.make_user("student1", "مریم", "کریمی", "student")
        student2 = self.make_user("student2", "رضا", "محمدی", "student")
        student3 = self.make_user("student3", "زهرا", "حسینی", "student")

        # دوره‌ها؛ زمان‌ها نسبت به امروز تعیین می‌شوند.
        start = timezone.localtime().replace(hour=17, minute=0, second=0, microsecond=0) + timedelta(days=7)
        courses_data = [
            ("برنامه‌نویسی وب با جنگو", programming, teacher1, 20, 2500000,
             "آشنایی با معماری MVT، مدل‌ها، viewها، templateها و فرم‌ها در جنگو."),
            ("مقدمات پایتون", programming, teacher1, 30, 0,
             "متغیرها، شرط‌ها، حلقه‌ها، توابع و کار با فایل در زبان پایتون."),
            ("طراحی پایگاه داده با PostgreSQL", database, teacher2, 15, 1800000,
             "مدل‌سازی داده، نرمال‌سازی و نوشتن کوئری‌های SQL."),
            ("HTML و CSS مقدماتی", design, teacher2, 2, 900000,
             "ساخت صفحه‌های وب ساده و واکنش‌گرا با HTML و CSS."),
        ]
        courses = []
        for index, (title, category, teacher, capacity, price, description) in enumerate(courses_data):
            course_start = start + timedelta(days=index * 3)
            course = Course.objects.create(
                title=title,
                description=description,
                category=category,
                instructor=teacher,
                capacity=capacity,
                price=price,
                start_time=course_start,
                end_time=course_start + timedelta(weeks=4),
            )
            courses.append(course)

            # برای هر دوره سه جلسه هفتگی دوساعته
            for number in range(1, 4):
                lesson_start = course_start + timedelta(weeks=number - 1)
                Lesson.objects.create(
                    course=course,
                    number=number,
                    title=f"جلسه {number} - {title}",
                    start_time=lesson_start,
                    end_time=lesson_start + timedelta(hours=2),
                )

        # ثبت‌نام‌ها؛ دوره چهارم با ظرفیت ۲ نفر پر می‌شود تا حالت «تکمیل ظرفیت» دیده شود.
        Enrollment.objects.create(student=student1, course=courses[0], grade=18.5, evaluation="فعال و منظم")
        Enrollment.objects.create(student=student2, course=courses[0])
        Enrollment.objects.create(student=student1, course=courses[2])
        Enrollment.objects.create(student=student2, course=courses[3])
        Enrollment.objects.create(student=student3, course=courses[3], grade=16)

        # پس از ذخیره قطعی داده‌ها، موفقیت دستور را بدون رمز آزمایشی در log می‌نویسد.
        transaction.on_commit(lambda: logger.info("Seed data loaded"))
        self.stdout.write(self.style.SUCCESS(
            f"Test data loaded. Password of all test users: {TEST_PASSWORD}"
        ))
