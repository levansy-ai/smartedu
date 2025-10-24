from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.exceptions import ValidationError
import markdown
from markupsafe import Markup


# ----------------------------
# User
# ----------------------------
class UserRole(models.TextChoices):
    STUDENT = 'student', _('Học sinh')
    TEACHER = 'teacher', _('Giáo viên')
    ADMIN = 'admin', _('Quản trị viên')


class User(AbstractUser):
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.STUDENT
    )
    grade_level = models.CharField(
        max_length=2,
        choices=[(str(i), f"Lớp {i}") for i in range(6, 13)],
        null=True,
        blank=True
    )
    full_name = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = _('Người dùng')
        verbose_name_plural = _('Người dùng')

    def __str__(self):
        return self.username


# ----------------------------
# Feature
# ----------------------------
class Feature(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = _('Tính năng')
        verbose_name_plural = _('Tính năng')


# ----------------------------
# Lesson
# ----------------------------
class Difficulty(models.TextChoices):
    EASY = 'easy', _('Dễ')
    MEDIUM = 'medium', _('Trung bình')
    HARD = 'hard', _('Khó')


class Lesson(models.Model):
    title = models.CharField(max_length=255, verbose_name="Tiêu đề")
    grade = models.CharField(
        max_length=2,
        choices=[(str(i), f"Lớp {i}") for i in range(6, 13)],
        default="6"
    )
    subject = models.CharField(
        max_length=20,
        choices=[
            ("toan", "Toán học"), ("ly", "Vật lý"), ("hoa", "Hóa học"),
            ("sinh", "Sinh học"), ("van", "Ngữ văn"), ("su", "Lịch sử"),
            ("dia", "Địa lý"), ("anh", "Tiếng Anh"), ("tin", "Tin học")
        ],
        default="toan"
    )
    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.MEDIUM
    )

    # Nội dung Markdown
    description_markdown = models.TextField(blank=True, null=True)
    theory_markdown = models.TextField(blank=True, null=True)
    practice_markdown = models.TextField(blank=True, null=True)
    solution_markdown = models.TextField(blank=True, null=True)

    # Media
    image = models.ImageField(upload_to="lessons/images/", blank=True, null=True)
    video = models.FileField(upload_to="lessons/videos/", blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="created_lessons"
    )

    def __str__(self):
        return f"{self.title} - {self.get_subject_display()} ({self.get_grade_display()})"

    class Meta:
        verbose_name = _("Bài học")
        verbose_name_plural = _("Bài học")

    # ----------------------------
    # Markdown -> HTML
    # ----------------------------
    def _markdown_to_html(self, markdown_text):
        if not markdown_text:
            return ""
        html = markdown.markdown(markdown_text, extensions=['fenced_code', 'tables'])
        return Markup(html)

    @property
    def description_html(self):
        return self._markdown_to_html(self.description_markdown)

    @property
    def theory_html(self):
        return self._markdown_to_html(self.theory_markdown)

    @property
    def practice_html(self):
        return self._markdown_to_html(self.practice_markdown)

    @property
    def solution_html(self):
        return self._markdown_to_html(self.solution_markdown)

    # ----------------------------
    # Video HTML
    # ----------------------------
    @property
    def video_html(self):
        if self.video:
            return Markup(
                f'<video controls width="100%"><source src="{self.video.url}" type="video/mp4">Trình duyệt không hỗ trợ video.</video>'
            )
        return ''


# ----------------------------
# Slide
# ----------------------------
class Slide(models.Model):
    lesson = models.ForeignKey(Lesson, related_name="slides", on_delete=models.CASCADE)
    ggb_id = models.CharField(max_length=50, help_text="ID GeoGebra (lấy từ link chia sẻ)")
    caption = models.TextField(blank=True, null=True, help_text="Mô tả / ghi chú cho slide")

    def __str__(self):
        return f"Slide {self.id} - {self.lesson.title}"

    class Meta:
        verbose_name = _("Slide")
        verbose_name_plural = _("Slide")


# ----------------------------
# MediaFile
# ----------------------------
class MediaFile(models.Model):
    class FileType(models.TextChoices):
        IMAGE = 'image', _('Hình ảnh')
        VIDEO = 'video', _('Video')
        DOCUMENT = 'document', _('Tài liệu')
        AUDIO = 'audio', _('Âm thanh')
        ARCHIVE = 'archive', _('File nén')
        OTHER = 'other', _('Khác')

    file = models.FileField(upload_to='media_files/%Y/%m/%d/')
    title = models.CharField(max_length=200)
    file_type = models.CharField(max_length=20, choices=FileType.choices)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    size = models.BigIntegerField(default=0)  # bytes

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = _('Tệp tin')
        verbose_name_plural = _('Tệp tin')


# ----------------------------
# Exercise
# ----------------------------
class Exercise(models.Model):
    class ExerciseType(models.TextChoices):
        MULTIPLE_CHOICE = "mcq", _("Trắc nghiệm")
        SHORT_ANSWER = "short", _("Tự luận ngắn")
        NUMERIC = "numeric", _("Số học")
        ESSAY = "essay", _("Tự luận dài")

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='exercises')

    question_markdown = models.TextField(default="Nội dung chưa có")
    solution_markdown = models.TextField(blank=True, null=True)
    options = models.JSONField(null=True, blank=True)  # chỉ dùng cho MCQ
    points = models.IntegerField(default=1)
    exercise_type = models.CharField(
        max_length=20,
        choices=ExerciseType.choices,
        default=ExerciseType.SHORT_ANSWER,
    )
    attachments = models.ManyToManyField(MediaFile, blank=True, related_name='exercises')
    ggb_id = models.CharField(max_length=50, blank=True, null=True, help_text=_("ID GeoGebra (lấy từ link chia sẻ)"))

    def __str__(self):
        return f"Bài tập {self.id} - {self.lesson.title}"

    # ----------------------------
    # Markdown -> HTML
    # ----------------------------
    @property
    def question_html(self):
        html = markdown.markdown(self.question_markdown or '', extensions=['fenced_code', 'tables'])
        return Markup(html)

    @property
    def solution_html(self):
        html = markdown.markdown(self.solution_markdown or '', extensions=['fenced_code', 'tables'])
        return Markup(html)

    # ----------------------------
    # Validator
    # ----------------------------
    def clean(self):
        if self.exercise_type != self.ExerciseType.MULTIPLE_CHOICE and self.options:
            raise ValidationError("Chỉ MCQ mới được phép có options.")


# ----------------------------
# Progress
# ----------------------------
class Progress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progress')
    completed = models.BooleanField(default=False)
    completion_date = models.DateTimeField(null=True, blank=True)
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    attempts = models.IntegerField(default=0)
    last_attempt = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = _('Tiến độ')
        verbose_name_plural = _('Tiến độ')
        unique_together = ('user', 'lesson')


# ----------------------------
# Schedule
# ----------------------------
class Schedule(models.Model):
    DAY_CHOICES = [
        ("mon", "Thứ Hai"), ("tue", "Thứ Ba"), ("wed", "Thứ Tư"),
        ("thu", "Thứ Năm"), ("fri", "Thứ Sáu"), ("sat", "Thứ Bảy"), ("sun", "Chủ Nhật"),
    ]
    GRADE_CHOICES = [(str(i), f"Lớp {i}") for i in range(6, 13)]
    SUBJECT_CHOICES = [
        ("toan", "Toán học"), ("ly", "Vật lý"), ("hoa", "Hóa học"),
        ("sinh", "Sinh học"), ("van", "Ngữ văn"), ("su", "Lịch sử"),
        ("dia", "Địa lý"), ("anh", "Tiếng Anh"), ("tin", "Tin học"),
    ]

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="created_schedules"
    )

    title = models.CharField(max_length=255, blank=True, null=True)
    subject = models.CharField(max_length=20, choices=SUBJECT_CHOICES, default="toan")
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES, default="6")
    day_of_week = models.CharField(max_length=3, choices=DAY_CHOICES, default="mon")
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.get_subject_display()} - {self.get_grade_display()} ({self.get_day_of_week_display()})"

    class Meta:
        verbose_name = _('Thời khóa biểu')
        verbose_name_plural = _('Thời khóa biểu')
        indexes = [
            models.Index(fields=['grade', 'day_of_week', 'subject']),
        ]


# ----------------------------
# Exam
# ----------------------------
class Exam(models.Model):
    lesson = models.ForeignKey(Lesson, related_name="exams", on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    exercises = models.ManyToManyField("Exercise", related_name="exams", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def total_points(self):
        return sum(ex.points for ex in self.exercises.all())


# ----------------------------
# Submission
# ----------------------------
def submission_upload_path(instance, filename):
    return f"submissions/lesson_{instance.lesson.id}/user_{instance.user.id}/{filename}"


class Submission(models.Model):
    lesson = models.ForeignKey(Lesson, related_name="submissions", on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    file = models.FileField(upload_to=submission_upload_path, null=True, blank=True)
    answers = models.JSONField(null=True, blank=True)
    score = models.FloatField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.lesson.title} - {self.submitted_at}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Cập nhật Progress
        progress, created = Progress.objects.get_or_create(user=self.user, lesson=self.lesson)
        total_score = self.answers_detail.aggregate(total=models.Sum('score'))['total'] or 0
        progress.score = total_score
        progress.completed = total_score > 0
        progress.completion_date = timezone.now() if progress.completed else None
        progress.attempts += 1
        progress.last_attempt = timezone.now()
        progress.save()


class SubmissionAnswer(models.Model):
    submission = models.ForeignKey("Submission", related_name="answers_detail", on_delete=models.CASCADE)
    exercise = models.ForeignKey("Exercise", on_delete=models.CASCADE)
    answer_text = models.TextField(blank=True, null=True)
    score = models.FloatField(default=0)

    class Meta:
        verbose_name = _('Câu trả lời')
        verbose_name_plural = _('Câu trả lời')
        unique_together = ('submission', 'exercise')

    def __str__(self):
        return f"Answer {self.id} - {self.exercise.lesson.title} - Exercise {self.exercise.id}"


# ----------------------------
# Notification
# ----------------------------
class Notification(models.Model):
    class NotificationType(models.TextChoices):
        SYSTEM = 'system', _('Hệ thống')
        LESSON = 'lesson', _('Bài học')
        REMINDER = 'reminder', _('Nhắc nhở')

    class Priority(models.TextChoices):
        LOW = 'low', _('Thấp')
        MEDIUM = 'medium', _('Trung bình')
        HIGH = 'high', _('Cao')

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    message = models.TextField()
    notify_date = models.DateTimeField()
    is_read = models.BooleanField(default=False)
    type = models.CharField(max_length=20, choices=NotificationType.choices, default=NotificationType.SYSTEM)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Thông báo')
        verbose_name_plural = _('Thông báo')
        ordering = ['-notify_date', '-priority']

    def __str__(self):
        return f"{self.user.username} - {self.title} ({self.get_priority_display()})"


# ----------------------------
# LessonNote
# ----------------------------
class LessonNote(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lesson_notes"
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="notes"
    )
    content = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "lesson")
        verbose_name = "Ghi chú"
        verbose_name_plural = "Ghi chú"

    def __str__(self):
        return f"Ghi chú của {self.user.username} - {self.lesson.title}"
