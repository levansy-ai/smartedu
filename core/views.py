from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Avg
from django.utils import timezone
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.http import HttpResponse
import datetime
import uuid
import markdown
from streamlit import form
from .models import Lesson, LessonNote
from .forms import LessonNoteForm

from .models import (
    Feature, Lesson, Exercise, Progress, Schedule, User
)
from .forms import (
    CustomUserCreationForm, LoginForm, LessonForm, ScheduleForm
)


def render_markdown(md_text):
    """
    Chuyển Markdown sang HTML an toàn,
    hỗ trợ code block, bảng, và MathJax.
    """
    if not md_text:
        return ""
    return mark_safe(markdown.markdown(
        md_text,
        extras=[
            "fenced-code-blocks",
            "tables",
            "strike",
            "toc",
            "footnotes",
            "codehilite",
            "task_list"
        ]
    ))



# -------------------------------
# Home
# -------------------------------
# core/views.py
from django.shortcuts import render
from django.utils import timezone
from .models import Lesson, Schedule

def home(request):
    """
    Trang chủ: hiển thị bài học nổi bật và lịch học sắp tới
    """
    # Lấy 6 bài học mới nhất
    lessons = Lesson.objects.all().order_by('-id')[:6]

    # Lấy 6 lịch học sắp tới
    upcoming_schedules = Schedule.objects.filter(
        start_time__gte=timezone.now()
    ).order_by('start_time')[:6]

    context = {
        'lessons': lessons,
        'upcoming_schedules': upcoming_schedules,
    }
    return render(request, 'home.html', context)

# -------------------------------
# Auth
# -------------------------------
def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Đăng ký tài khoản thành công!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data.get('remember_me', False)
            
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if not remember_me:
                    request.session.set_expiry(0)
                messages.success(request, f'Chào mừng {user.username} đã đăng nhập!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng.')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Bạn đã đăng xuất thành công.')
    return redirect('home')

# -------------------------------
# Dashboard
# -------------------------------
def dashboard(request):
    progress_list = Progress.objects.filter(user=request.user).select_related('lesson')
    
    completed_count = progress_list.filter(completed=True).count()
    in_progress_count = progress_list.filter(completed=False).count()
    total_lessons = Lesson.objects.count()
    
    avg_score = progress_list.filter(completed=True).aggregate(avg_score=Avg('score'))['avg_score'] or 0
    recent_lessons = Lesson.objects.order_by('-created_at')[:5]
    
    return render(request, 'dashboard.html', {
        'progress': progress_list,
        'completed_count': completed_count,
        'in_progress_count': in_progress_count,
        'total_lessons': total_lessons,
        'avg_score': avg_score,
        'recent_lessons': recent_lessons,
    })

# -------------------------------
# Schedule
# -------------------------------
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils import timezone
import datetime
import uuid

from .models import Schedule
from .forms import ScheduleForm

# -------------------------------
# List schedules
# -------------------------------
from django.shortcuts import render
from .models import Schedule

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Schedule

@login_required
def schedule_list(request):
    # Chỉ lấy lịch do user hiện tại tạo
    schedules = Schedule.objects.filter(created_by=request.user).order_by("day_of_week", "start_time")

    # Lấy tham số lọc từ URL
    day = request.GET.get("day")
    grade = request.GET.get("grade")
    subject = request.GET.get("subject")

    if day:
        schedules = schedules.filter(day_of_week=day)
    if grade:
        schedules = schedules.filter(grade=grade)
    if subject:
        schedules = schedules.filter(subject=subject)

    context = {
        "schedules": schedules,
        "day_choices": Schedule.DAY_CHOICES,
        "grade_choices": Schedule.GRADE_CHOICES,
        "subject_choices": Schedule.SUBJECT_CHOICES,
    }
    return render(request, "schedule_list.html", context)


# -------------------------------
# Create schedule
# -------------------------------
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Schedule
from .forms import ScheduleForm

# -------------------------------
# Create schedule
# -------------------------------
@login_required
def schedule_create(request):
    if request.method == "POST":
        form = ScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.created_by = request.user   # ✅ gán đúng field
            schedule.save()
            messages.success(request, "Đã thêm lịch học thành công.")
            return redirect("schedule_list")
    else:
        form = ScheduleForm()
    return render(request, "schedule_form.html", {"form": form, "title": "➕ Thêm lịch học"})


# -------------------------------
# Update schedule
# -------------------------------
@login_required
def schedule_update(request, pk):
    schedule = get_object_or_404(Schedule, pk=pk, created_by=request.user)  # ✅ chỉ cho phép sửa lịch của mình

    if request.method == "POST":
        form = ScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            updated_schedule = form.save(commit=False)
            updated_schedule.created_by = request.user  # ✅ đảm bảo không bị mất thông tin created_by
            updated_schedule.save()
            messages.success(request, "Đã cập nhật lịch học.")
            return redirect("schedule_list")
    else:
        form = ScheduleForm(instance=schedule)

    return render(request, "schedule_form.html", {"form": form, "title": "✏️ Sửa lịch học"})



# -------------------------------
# Delete schedule
# -------------------------------
@login_required
def schedule_delete(request, pk):
    schedule = get_object_or_404(Schedule, pk=pk, created_by=request.user)  # ✅ sửa ở đây
    if request.method == "POST":
        schedule.delete()
        messages.success(request, "Đã xóa lịch học.")
        return redirect("schedule_list")
    return render(request, "schedule_confirm_delete.html", {"schedule": schedule})


# -------------------------------
# Export schedule to ICS
# -------------------------------
from django.http import HttpResponse
from icalendar import Calendar, Event
from django.utils.timezone import now
from .models import Schedule

def schedule_export_ics(request):
    cal = Calendar()
    cal.add('prodid', '-//My School Calendar//mxm.dk//')
    cal.add('version', '2.0')

    if request.user.is_superuser:
        schedules = Schedule.objects.all()
    else:
        schedules = Schedule.objects.filter(created_by=request.user)

    for s in schedules:
        event = Event()
        event.add('summary', s.title or f"{s.get_subject_display()} - {s.get_grade_display()}")
        event.add('dtstart', s.start_time)
        event.add('dtend', s.end_time)
        event.add('description', f"Lớp: {s.get_grade_display()}, Môn: {s.get_subject_display()}, Thứ: {s.get_day_of_week_display()}")
        event.add('dtstamp', now())
        cal.add_component(event)

    response = HttpResponse(cal.to_ical(), content_type='text/calendar')
    response['Content-Disposition'] = 'attachment; filename=schedule.ics'
    return response



# -------------------------------
# Lesson CRUD & Markdown render
# -------------------------------
def render_markdown(md_text):
    if not md_text:
        return ""
    return mark_safe(markdown.markdown(
        md_text,
        extras=["fenced-code-blocks", "tables", "strike", "toc", "footnotes"]
    ))

from django.shortcuts import render
from django.db.models import Q
from .models import Lesson

def lesson_list(request):
    lessons = Lesson.objects.all().order_by("-created_at")

    # Lọc theo từ khóa tìm kiếm
    q = request.GET.get("q")
    if q:
        lessons = lessons.filter(title__icontains=q)

    # Lọc theo môn học
    subject = request.GET.get("subject")
    if subject:
        lessons = lessons.filter(subject=subject)

    # Lọc theo khối lớp
    grade = request.GET.get("grade")
    if grade:
        lessons = lessons.filter(grade=grade)

    # Lọc theo độ khó
    difficulty = request.GET.get("difficulty")
    if difficulty:
        lessons = lessons.filter(difficulty=difficulty)

    # Lấy choices từ model fields (dict: key -> label)
    subjects = dict(Lesson._meta.get_field("subject").choices)
    grades = dict(Lesson._meta.get_field("grade").choices)
    difficulties = dict(Lesson._meta.get_field("difficulty").choices)

    context = {
        "lessons": lessons,
        "subjects": subjects,
        "grades": grades,
        "difficulties": difficulties,
    }
    return render(request, "lessons_list.html", context)



# def lesson_detail(request, pk):
#     lesson = get_object_or_404(Lesson, pk=pk)
#     theory_html = render_markdown(lesson.theory_markdown)
#     practice_html = render_markdown(lesson.practice_markdown)
#     return render(request, 'lesson_detail.html', {
#         'lesson': lesson,
#         'theory_html': theory_html,
#         'practice_html': practice_html
#     })




# core/views.py
# core/views.py
from django.shortcuts import render, get_object_or_404
from .models import Lesson
import markdown

from django.shortcuts import render, get_object_or_404
from .models import Lesson
import markdown


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Lesson, Submission
from .forms import SubmissionForm
import markdown


from .forms import SubmissionForm
from .models import Lesson, Submission, Exam
from django.contrib import messages

def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    # Lấy note cũ hoặc tạo mới
    # Lấy ghi chú của user hiện tại
    note, _ = LessonNote.objects.get_or_create(user=request.user, lesson=lesson)

    if request.method == "POST" and "save_note" in request.POST:
        form = LessonNoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
    else:
        form = LessonNoteForm(instance=note)


    md_extensions = ['fenced_code', 'codehilite', 'tables', 'toc']
    description_html = markdown.markdown(lesson.description_markdown or '', extensions=md_extensions)
    theory_html = markdown.markdown(lesson.theory_markdown or '', extensions=md_extensions)
    practice_html = markdown.markdown(lesson.practice_markdown or '', extensions=md_extensions)
    solution_html = markdown.markdown(lesson.solution_markdown or '', extensions=md_extensions)

    # Xử lý form nộp bài
    if request.method == "POST":
        submission_form = SubmissionForm(request.POST, request.FILES)
        if submission_form.is_valid():
            submission = submission_form.save(commit=False)
            submission.lesson = lesson
            submission.user = request.user
            submission.save()
            messages.success(request, "Nộp bài thành công!")
            return redirect("lesson_detail", pk=pk)
    else:
        submission_form = SubmissionForm()

    # Lấy ghi chú của user cho bài học (nếu chưa có thì tạo mới)
    note, created = LessonNote.objects.get_or_create(user=request.user, lesson=lesson)

    if request.method == "POST" and "save_note" in request.POST:
        form = LessonNoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            return redirect("lesson_detail", pk=pk)
    else:
        form = LessonNoteForm(instance=note)


    # Các kỳ thi
    exams = lesson.exams.all()

    # Bài đã nộp của user
    user_submissions = Submission.objects.filter(lesson=lesson, user=request.user)

    context = {
        'lesson': lesson,
        'description_html': description_html,
        'theory_html': theory_html,
        'practice_html': practice_html,
        "exercises": lesson.exercises.all(),
        'solution_html': solution_html,
        'submission_form': submission_form,
        'user_submissions': user_submissions,
        'exams': lesson.exams.all(),
        "note_form": form,
    }
    return render(request, 'lesson_detail.html', context)



def lesson_create(request):
    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.created_at = timezone.now()
            lesson.save()
            return redirect('lesson_list')
    else:
        form = LessonForm()
    return render(request, 'lesson_form.html', {'form': form, 'title': 'Thêm bài học'})

def lesson_edit(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == 'POST':
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            return redirect('lesson_list')
    else:
        form = LessonForm(instance=lesson)
    return render(request, 'lesson_form.html', {'form': form, 'title': 'Sửa bài học'})

def lesson_delete(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == 'POST':
        lesson.delete()
        return redirect('lesson_list')
    return render(request, 'lesson_confirm_delete.html', {'lesson': lesson})


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Exam, Submission, Notification
from .forms import ExamForm, SubmissionForm, NotificationForm

# Exam views
@login_required
def exam_list(request):
    exams = Exam.objects.all().order_by("-created_at")
    return render(request, "exam_list.html", {"exams": exams})

@login_required
def exam_create(request):
    if request.method == "POST":
        form = ExamForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("exam_list")
    else:
        form = ExamForm()
    return render(request, "exam_form.html", {"form": form})

from django.contrib.auth.decorators import login_required
from .models import Exam, Submission
from django.contrib import messages


@login_required
def exam_detail(request, pk):
    """
    Hiển thị thông tin chi tiết một kỳ thi (Exam).
    """
    exam = get_object_or_404(Exam, pk=pk)
    lesson = exam.lesson

    return render(request, "exam_detail.html", {
        "exam": exam,
        "lesson": lesson,
    })

@login_required
def exam_start(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    lesson = exam.lesson
    md_extensions = ['fenced_code', 'codehilite', 'tables']

    for ex in exam.exercises.all():
        ex.question_markdown_html = markdown.markdown(ex.question_markdown or '', extensions=md_extensions)

    if request.method == "POST":
        total_score = 0
        answers = {}

        for ex in exam.exercises.all():
            user_answer = request.POST.get(f"answer_{ex.id}", "").strip()
            answers[str(ex.id)] = user_answer

            # ---- Grading theo loại ----
            if ex.exercise_type == Exercise.ExerciseType.MULTIPLE_CHOICE:
                if user_answer == (ex.solution_markdown or "").strip():
                    total_score += ex.points

            elif ex.exercise_type == Exercise.ExerciseType.NUMERIC:
                try:
                    if float(user_answer) == float(ex.solution_markdown):
                        total_score += ex.points
                except Exception:
                    pass

            elif ex.exercise_type == Exercise.ExerciseType.SHORT_ANSWER:
                if user_answer.lower() == (ex.solution_markdown or "").strip().lower():
                    total_score += ex.points

            elif ex.exercise_type == Exercise.ExerciseType.ESSAY:
                # Tự luận dài: tạm thời chưa auto-grade (cần chấm tay hoặc AI)
                pass

        max_score = exam.total_points() or 1
        percent_score = round((total_score / max_score) * 100, 2)

        submission = Submission.objects.create(
            lesson=lesson,
            user=request.user,
            answers=answers,
            score=percent_score,
        )
        messages.success(request, f"Nộp bài thành công! Điểm: {percent_score}")
        return redirect("exam_detail", pk=exam.pk)

    return render(request, "exam_start.html", {
        "exam": exam,
        "lesson": lesson,
    })



# Submission views
@login_required
def submission_list(request):
    submissions = Submission.objects.filter(user=request.user).select_related("lesson")
    return render(request, "submission_list.html", {"submissions": submissions})

@login_required
def submission_create(request, lesson_id):
    if request.method == "POST":
        form = SubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.user = request.user
            submission.lesson_id = lesson_id
            submission.save()
            return redirect("submission_list")
    else:
        form = SubmissionForm()
    return render(request, "submission_form.html", {"form": form})

from django import forms
from .models import Submission


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ["file", "answers"]
        widgets = {
            "answers": forms.Textarea(attrs={"rows": 4, "placeholder": "Nhập câu trả lời hoặc ghi chú..."}),
        }


# Notification views
@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "notification_list.html", {"notifications": notifications})

@login_required
def notification_mark_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    notif.is_read = True
    notif.save()
    return redirect("notification_list")


