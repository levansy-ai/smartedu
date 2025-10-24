from django.conf import settings
from django.urls import path
from streamlit import status
from . import views

urlpatterns = [
    # Trang chủ + auth
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Quản lý lịch học (Schedule)
    path('schedules/', views.schedule_list, name='schedule_list'),
    path('schedules/new/', views.schedule_create, name='schedule_create'),
    path('schedules/<int:pk>/edit/', views.schedule_update, name='schedule_update'),
    path('schedules/<int:pk>/delete/', views.schedule_delete, name='schedule_delete'),
    path("schedule/export/ics/", views.schedule_export_ics, name="schedule_export_ics"),

    # Quản lý bài học (Lesson)
    path('lessons/', views.lesson_list, name='lesson_list'),
    path('lessons/create/', views.lesson_create, name='lesson_create'),
    path('lessons/<int:pk>/', views.lesson_detail, name='lesson_detail'),
    path('lessons/<int:pk>/edit/', views.lesson_edit, name='lesson_edit'),
    path('lessons/<int:pk>/delete/', views.lesson_delete, name='lesson_delete'),

    # Exam
    path("exams/", views.exam_list, name="exam_list"),
    path("exams/create/", views.exam_create, name="exam_create"),

    path("exams/<int:pk>/", views.exam_detail, name="exam_detail"),
    path("exams/<int:pk>/start/", views.exam_start, name="exam_start"),

    # Submission
    path("submissions/", views.submission_list, name="submission_list"),
    path("submissions/create/<int:lesson_id>/", views.submission_create, name="submission_create"),

    # Notification
    path("notifications/", views.notification_list, name="notification_list"),
    path("notifications/read/<int:pk>/", views.notification_mark_read, name="notification_mark_read"),
]




