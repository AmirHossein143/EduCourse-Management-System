import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.cache import patch_vary_headers
from django.views.generic import DetailView, ListView

from accounts.utils import get_instructor
from enrollments.models import Enrollment

from .forms import CourseForm, CourseSearchForm, LessonForm
from .models import Category, Course, Lesson


logger = logging.getLogger(__name__)


def home(request):
    # شناسه‌ها را از session می‌خواند تا کارت‌ها به ترتیب بازدید و فقط برای دوره‌های موجود نمایش داده شوند.
    recent_ids = request.session.get("recent_course_ids", [])
    courses_by_id = Course.objects.with_student_count().in_bulk(recent_ids)
    context = {
        "latest_courses": Course.objects.with_student_count().order_by("-created_at")[:6],
        "recent_courses": [courses_by_id[pk] for pk in recent_ids if pk in courses_by_id],
        "categories": Category.objects.all(),
    }
    return render(request, "courses/home.html", context)


class CourseListView(ListView):
    """فهرست همه دوره‌ها با امکان جستجو بر اساس عنوان و موضوع."""

    template_name = "courses/course_list.html"
    context_object_name = "courses"

    def get_queryset(self):
        courses = Course.objects.with_student_count().order_by("start_time")
        self.form = CourseSearchForm(self.request.GET)
        if self.form.is_valid():
            q = self.form.cleaned_data["q"]
            category = self.form.cleaned_data["category"]
            if q:
                courses = courses.search(q)
            if category:
                courses = courses.filter(category=category)
        return courses

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.form
        # زمان بازدید قبلی را از cookie مرورگر برای نمایش در فهرست می‌خواند.
        context["last_visit"] = self.request.COOKIES.get("last_course_list_visit")
        return context

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        # پاسخ به cookie وابسته است و زمان فعلی برای بازدید بعدی تا ۳۰ روز در مرورگر می‌ماند.
        patch_vary_headers(response, ["Cookie"])
        if request.method == "GET":
            response.set_cookie(
                "last_course_list_visit",
                timezone.localtime().strftime("%Y/%m/%d %H:%M"),
                max_age=30 * 24 * 60 * 60,
                httponly=True,
                samesite="Lax",
                secure=request.is_secure(),
                path=request.path,
            )
        return response


class CourseDetailView(DetailView):
    """جزئیات یک دوره، جلسه‌ها و وضعیت ثبت‌نام کاربر فعلی."""

    template_name = "courses/course_detail.html"
    context_object_name = "course"

    def get_queryset(self):
        return Course.objects.with_student_count()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.object
        user = self.request.user

        # پنج دوره آخر را در session نگه می‌دارد تا صفحه اصلی بازدیدهای اخیر را بدون تکرار نشان دهد.
        if self.request.method == "GET":
            recent_ids = self.request.session.get("recent_course_ids", [])
            if course.pk in recent_ids:
                recent_ids.remove(course.pk)
            self.request.session["recent_course_ids"] = [course.pk] + recent_ids[:4]

        context["lessons"] = course.lessons.all()
        context["remaining"] = course.capacity - course.student_count
        context["is_owner"] = user.is_authenticated and course.instructor_id == user.id
        context["is_enrolled"] = (
            user.is_authenticated
            and user.is_student
            and Enrollment.objects.for_student(user).for_course(course).exists()
        )
        return context


def get_own_course(request, pk):
    """دوره را پیدا می‌کند و بررسی می‌کند که متعلق به مدرس واردشده باشد."""
    instructor = get_instructor(request)
    course = get_object_or_404(Course, pk=pk)
    if course.instructor_id != instructor.id:
        raise PermissionDenied("شما مدرس این دوره نیستید.")
    return course


@login_required
def teaching_courses(request):
    instructor = get_instructor(request)
    courses = Course.objects.taught_by(instructor).with_student_count().order_by("start_time")
    return render(request, "courses/teaching_courses.html", {"courses": courses})


@login_required
def course_create(request):
    instructor = get_instructor(request)
    if not Category.objects.exists():
        messages.error(request, "هنوز موضوعی تعریف نشده است. از مدیر سایت بخواهید موضوع اضافه کند.")
        return redirect("courses:teaching")

    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = instructor  # مدرس دوره همان کاربر واردشده است.
            course.save()
            # ساخت موفق دوره را با شناسه دوره و مدرس ثبت می‌کند تا قابل پیگیری باشد.
            logger.info("Course created: course_id=%s instructor_id=%s", course.pk, instructor.pk)
            messages.success(request, "دوره ثبت شد. حالا می‌توانید جلسه‌های آن را اضافه کنید.")
            return redirect("courses:detail", pk=course.pk)
    else:
        form = CourseForm()

    return render(request, "courses/course_form.html", {"form": form, "title": "تعریف دوره جدید"})


@login_required
def course_update(request, pk):
    course = get_own_course(request, pk)
    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            # ذخیره ویرایش دوره را با شناسه‌ها ثبت می‌کند تا مشخص باشد چه کسی آن را ویرایش کرده است.
            logger.info("Course updated: course_id=%s instructor_id=%s", course.pk, request.user.pk)
            messages.success(request, "تغییرات دوره ذخیره شد.")
            return redirect("courses:detail", pk=course.pk)
    else:
        form = CourseForm(instance=course)

    context = {"form": form, "course": course, "title": f"ویرایش دوره «{course.title}»"}
    return render(request, "courses/course_form.html", context)


@login_required
def lesson_create(request, course_id):
    course = get_own_course(request, course_id)
    # instance با دوره ساخته می‌شود تا اعتبارسنجی فرم، دوره را بشناسد.
    lesson = Lesson(course=course)
    if request.method == "POST":
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            # افزودن جلسه را ثبت می‌کند تا تاریخچه تغییرهای دوره مشخص باشد.
            logger.info("Lesson created: lesson_id=%s course_id=%s", lesson.pk, course.pk)
            messages.success(request, "جلسه اضافه شد.")
            return redirect("courses:detail", pk=course.pk)
    else:
        next_number = course.lessons.count() + 1
        form = LessonForm(instance=lesson, initial={"number": next_number})

    context = {"form": form, "course": course, "title": "افزودن جلسه"}
    return render(request, "courses/lesson_form.html", context)


@login_required
def lesson_update(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    course = get_own_course(request, lesson.course_id)
    if request.method == "POST":
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            # ویرایش جلسه را ثبت می‌کند تا تغییرهای جلسه قابل پیگیری باشند.
            logger.info("Lesson updated: lesson_id=%s course_id=%s", lesson.pk, course.pk)
            messages.success(request, "جلسه ویرایش شد.")
            return redirect("courses:detail", pk=course.pk)
    else:
        form = LessonForm(instance=lesson)

    context = {"form": form, "course": course, "title": f"ویرایش جلسه {lesson.number}"}
    return render(request, "courses/lesson_form.html", context)


@login_required
def lesson_delete(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    course = get_own_course(request, lesson.course_id)
    # با GET صفحه تأیید نمایش داده می‌شود و فقط با POST حذف انجام می‌شود.
    if request.method == "POST":
        lesson_id = lesson.pk
        lesson.delete()
        # حذف موفق را با شناسه قبلی جلسه ثبت می‌کند چون delete شناسه شیء را خالی می‌کند.
        logger.info("Lesson deleted: lesson_id=%s course_id=%s", lesson_id, course.pk)
        messages.success(request, "جلسه حذف شد.")
        return redirect("courses:detail", pk=course.pk)

    return render(request, "courses/lesson_confirm_delete.html", {"lesson": lesson, "course": course})
