from django.urls import path

from . import views


app_name = "enrollments"

urlpatterns = [
    path("enroll/<int:course_id>/", views.enroll, name="enroll"),
    path("my/", views.my_enrollments, name="my"),
    path("course/<int:course_id>/students/", views.course_students, name="course_students"),
    path("<int:pk>/grade/", views.grade_enrollment, name="grade"),
]
