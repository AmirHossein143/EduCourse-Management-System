from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView

from accounts.utils import get_instructor_profile, get_profile
from enrollments.models import Enrollment

from .forms import CourseForm, CourseSearchForm, LessonForm
from .models import Category, Course, Lesson


def course_queryset():
    """دوره‌ها به همراه موضوع، مدرس و تعداد دانشجوهای ثبت‌نام‌شده."""
    return (
        Course.objects.select_related("category", "instructor__user")
        .annotate(student_count=Count("enrollments"))
        .order_by("start_time")
    )


def home(request):
    context = {
        "latest_courses": course_queryset().order_by("-created_at")[:6],
        "categories": Category.objects.all(),
    }
    return render(request, "courses/home.html", context)


class CourseListView(ListView):
    """فهرست همه دوره‌ها با امکان جستجو بر اساس عنوان و موضوع."""

    template_name = "courses/course_list.html"
    context_object_name = "courses"

    def get_queryset(self):
        courses = course_queryset()
        self.form = CourseSearchForm(self.request.GET)
        if self.form.is_valid():
            q = self.form.cleaned_data["q"]
            category = self.form.cleaned_data["category"]
            if q:
                # Q برای جستجو در عنوان «یا» نام موضوع استفاده می‌شود.
                courses = courses.filter(Q(title__icontains=q) | Q(category__name__icontains=q))
            if category:
                courses = courses.filter(category=category)
        return courses

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.form
        return context


class CourseDetailView(DetailView):
    """جزئیات یک دوره، جلسه‌ها و وضعیت ثبت‌نام کاربر فعلی."""

    template_name = "courses/course_detail.html"
    context_object_name = "course"

    def get_queryset(self):
        return course_queryset()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.object
        profile = get_profile(self.request.user)

        context["lessons"] = course.lessons.all()
        context["remaining"] = course.capacity - course.student_count
        context["is_owner"] = profile is not None and course.instructor_id == profile.id
        context["is_enrolled"] = (
            profile is not None
            and profile.is_student
            and Enrollment.objects.filter(student=profile, course=course).exists()
        )
        return context


def get_own_course(request, pk):
    """دوره را پیدا می‌کند و بررسی می‌کند که متعلق به مدرس واردشده باشد."""
    instructor = get_instructor_profile(request)
    course = get_object_or_404(Course, pk=pk)
    if course.instructor_id != instructor.id:
        raise PermissionDenied("شما مدرس این دوره نیستید.")
    return course


@login_required
def teaching_courses(request):
    instructor = get_instructor_profile(request)
    courses = course_queryset().filter(instructor=instructor)
    return render(request, "courses/teaching_courses.html", {"courses": courses})


@login_required
def course_create(request):
    instructor = get_instructor_profile(request)
    if not Category.objects.exists():
        messages.error(request, "هنوز موضوعی تعریف نشده است. از مدیر سایت بخواهید موضوع اضافه کند.")
        return redirect("courses:teaching")

    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = instructor  # مدرس دوره همان کاربر واردشده است.
            course.save()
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
        lesson.delete()
        messages.success(request, "جلسه حذف شد.")
        return redirect("courses:detail", pk=course.pk)

    return render(request, "courses/lesson_confirm_delete.html", {"lesson": lesson, "course": course})
