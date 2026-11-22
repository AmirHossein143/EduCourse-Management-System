from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.utils import get_instructor_profile, get_student_profile
from courses.models import Course
from courses.views import get_own_course

from .forms import GradeForm
from .models import Enrollment


@login_required
@require_POST  # ثبت‌نام اطلاعات را تغییر می‌دهد، پس فقط با POST انجام می‌شود.
def enroll(request, course_id):
    student = get_student_profile(request)

    # select_for_update دوره را تا پایان تراکنش قفل می‌کند تا دو درخواست هم‌زمان
    # نتوانند بیشتر از ظرفیت ثبت‌نام کنند.
    with transaction.atomic():
        course = get_object_or_404(Course.objects.select_for_update(), pk=course_id)

        if Enrollment.objects.filter(student=student, course=course).exists():
            messages.warning(request, "شما قبلاً در این دوره ثبت‌نام کرده‌اید.")
        elif course.is_full():
            messages.error(request, "ظرفیت این دوره تکمیل شده است.")
        else:
            Enrollment.objects.create(student=student, course=course)
            messages.success(request, f"ثبت‌نام شما در دوره «{course.title}» انجام شد.")

    return redirect("courses:detail", pk=course.pk)


@login_required
def my_enrollments(request):
    student = get_student_profile(request)
    enrollments = (
        Enrollment.objects.filter(student=student)
        .select_related("course", "course__category", "course__instructor__user")
        .order_by("course__start_time")
    )
    return render(request, "enrollments/my_enrollments.html", {"enrollments": enrollments})


@login_required
def course_students(request, course_id):
    course = get_own_course(request, course_id)
    enrollments = course.enrollments.select_related("student__user").order_by("enrolled_at")
    context = {"course": course, "enrollments": enrollments}
    return render(request, "enrollments/course_students.html", context)


@login_required
def grade_enrollment(request, pk):
    instructor = get_instructor_profile(request)
    enrollment = get_object_or_404(
        Enrollment.objects.select_related("course", "student__user"), pk=pk
    )
    # فقط مدرس همان دوره اجازه ثبت نمره دارد.
    if enrollment.course.instructor_id != instructor.id:
        raise PermissionDenied("شما مدرس این دوره نیستید.")

    if request.method == "POST":
        form = GradeForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            messages.success(request, "نمره و ارزیابی ذخیره شد.")
            return redirect("enrollments:course_students", course_id=enrollment.course_id)
    else:
        form = GradeForm(instance=enrollment)

    return render(request, "enrollments/grade_form.html", {"form": form, "enrollment": enrollment})
