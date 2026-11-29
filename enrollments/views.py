import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.utils import get_instructor, get_student
from courses.models import Course
from courses.views import get_own_course

from .forms import GradeForm
from .models import Enrollment


logger = logging.getLogger(__name__)


@login_required
@require_POST  # ثبت‌نام اطلاعات را تغییر می‌دهد، پس فقط با POST انجام می‌شود.
def enroll(request, course_id):
    student = get_student(request)

    # select_for_update دوره را تا پایان تراکنش قفل می‌کند تا دو درخواست هم‌زمان
    # نتوانند بیشتر از ظرفیت ثبت‌نام کنند.
    with transaction.atomic():
        course = get_object_or_404(Course.objects.select_for_update(), pk=course_id)

        if Enrollment.objects.for_student(student).for_course(course).exists():
            # دلیل رد درخواست را ثبت می‌کند تا ثبت‌نام تکراری قابل تشخیص باشد.
            logger.warning("Duplicate enrollment: student_id=%s course_id=%s", student.pk, course.pk)
            messages.warning(request, "شما قبلاً در این دوره ثبت‌نام کرده‌اید.")
        elif course.is_full():
            # تکمیل ظرفیت را ثبت می‌کند تا دلیل رد درخواست مشخص باشد.
            logger.warning("Course full: student_id=%s course_id=%s", student.pk, course.pk)
            messages.error(request, "ظرفیت این دوره تکمیل شده است.")
        else:
            Enrollment.objects.create(student=student, course=course)
            # موفقیت را پس از ثبت قطعی تراکنش در دیتابیس می‌نویسد تا خطای ذخیره موفق حساب نشود.
            transaction.on_commit(
                lambda: logger.info("Enrollment created: student_id=%s course_id=%s", student.pk, course.pk)
            )
            messages.success(request, f"ثبت‌نام شما در دوره «{course.title}» انجام شد.")

    return redirect("courses:detail", pk=course.pk)


@login_required
def my_enrollments(request):
    student = get_student(request)
    enrollments = (
        Enrollment.objects.for_student(student)
        .select_related("course", "course__category", "course__instructor")
        .order_by("course__start_time")
    )
    return render(request, "enrollments/my_enrollments.html", {"enrollments": enrollments})


@login_required
def course_students(request, course_id):
    course = get_own_course(request, course_id)
    enrollments = Enrollment.objects.for_course(course).select_related("student").order_by("enrolled_at")
    context = {"course": course, "enrollments": enrollments}
    return render(request, "enrollments/course_students.html", context)


@login_required
def grade_enrollment(request, pk):
    instructor = get_instructor(request)
    enrollment = get_object_or_404(
        Enrollment.objects.select_related("course", "student"), pk=pk
    )
    # فقط مدرس همان دوره اجازه ثبت نمره دارد.
    if enrollment.course.instructor_id != instructor.id:
        raise PermissionDenied("شما مدرس این دوره نیستید.")

    if request.method == "POST":
        form = GradeForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            # تغییر نمره یا ارزیابی را ثبت می‌کند تا بدون ثبت متن ارزیابی قابل پیگیری باشد.
            if form.has_changed():
                logger.info(
                    "Grade or evaluation updated: enrollment_id=%s instructor_id=%s",
                    enrollment.pk,
                    instructor.pk,
                )
            messages.success(request, "نمره و ارزیابی ذخیره شد.")
            return redirect("enrollments:course_students", course_id=enrollment.course_id)
    else:
        form = GradeForm(instance=enrollment)

    return render(request, "enrollments/grade_form.html", {"form": form, "enrollment": enrollment})
