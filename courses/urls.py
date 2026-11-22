from django.urls import path

from . import views


app_name = "courses"

urlpatterns = [
    path("", views.CourseListView.as_view(), name="list"),
    path("<int:pk>/", views.CourseDetailView.as_view(), name="detail"),
    path("teaching/", views.teaching_courses, name="teaching"),
    path("new/", views.course_create, name="create"),
    path("<int:pk>/edit/", views.course_update, name="update"),
    path("<int:course_id>/lessons/new/", views.lesson_create, name="lesson_create"),
    path("lessons/<int:pk>/edit/", views.lesson_update, name="lesson_update"),
    path("lessons/<int:pk>/delete/", views.lesson_delete, name="lesson_delete"),
]
