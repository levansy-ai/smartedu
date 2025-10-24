from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Feature, Lesson, Schedule, Exercise, Progress, MediaFile, Slide,
    Exam, Submission, Notification
)


# -------------------------------
# Feature
# -------------------------------
@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ('title', 'icon', 'description')
    search_fields = ('title', 'description')


# -------------------------------
# Exercise + Inline
# -------------------------------
class ExerciseInline(admin.TabularInline):
    model = Exercise
    extra = 1
    fields = ('question_markdown', 'solution_markdown', 'points', 'ggb_id', 'attachments_preview')
    readonly_fields = ('attachments_preview',)

    def attachments_preview(self, obj):
        if obj.pk and obj.attachments.exists():
            return format_html(
                ''.join([
                    f'<a href="{a.file.url}" target="_blank">{a.title}</a><br>'
                    for a in obj.attachments.all()
                ])
            )
        return '-'
    attachments_preview.short_description = 'Tệp đính kèm'


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ('id', 'lesson', 'points', 'ggb_id')
    search_fields = ('lesson__title', 'question_markdown')
    list_filter = ('lesson__subject', 'lesson__grade')


# -------------------------------
# Slide Inline
# -------------------------------
class SlideInline(admin.TabularInline):
    model = Slide
    extra = 1
    fields = ('ggb_id', 'caption')


# -------------------------------
# Lesson
# -------------------------------
@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "get_grade_display", "get_subject_display",
                    "get_difficulty_display", "created_at")
    list_filter = ("grade", "subject", "difficulty", "created_at")
    search_fields = ("title", "description_markdown", "theory_markdown", "practice_markdown")
    ordering = ("-created_at",)
    inlines = [SlideInline, ExerciseInline]   # quản lý Slide và Bài tập trong Lesson


# -------------------------------
# Progress
# -------------------------------
@admin.register(Progress)
class ProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'lesson', 'completed', 'score', 'attempts', 'last_attempt')
    list_filter = ('completed',)
    search_fields = ('user__username', 'lesson__title')


# -------------------------------
# Schedule
# -------------------------------
@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "grade", "day_of_week", "start_time", "end_time", "created_by")
    list_filter = ("subject", "grade", "day_of_week")
    search_fields = ("title", "created_by__username", "created_by__full_name")


# -------------------------------
# Exam
# -------------------------------
@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("title", "lesson", "created_at")
    search_fields = ("title", "lesson__title")


# -------------------------------
# Submission
# -------------------------------
@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("lesson", "user", "score", "submitted_at")
    list_filter = ("lesson", "user")
    search_fields = ("lesson__title", "user__username")


# -------------------------------
# Notification
# -------------------------------
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "title", "notify_date", "is_read", "created_at")
    list_filter = ("is_read", "notify_date")
    search_fields = ("user__username", "title", "message")
