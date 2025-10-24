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
import markdown2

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
    return mark_safe(markdown2.markdown(
        md_text,
        extras=[
            "fenced-code-blocks",
            "tables",
            "strike",
            "toc",
            "footnotes"
        ]
    ))



# -------------------------------
# Home
# -------------------------------
def home(request):
    # Lấy 6 bài học mới nhất
    lessons = Lesson.objects.order_by('-created_at')[:6]
    # Lấy lịch sắp tới (có thể lọc theo user)
    upcoming_schedules = Schedule.objects.filter(user=request.user).order_by('day_of_week', 'start_time')[:6] if request.user.is_authenticated else []

    return render(request, 'home.html', {
        'lessons': lessons,
        'upcoming_schedules': upcoming_schedules
    })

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
def schedule_list(request):
    schedules = Schedule.objects.filter(user=request.user)
    return render(request, "schedule_list.html", {"schedules": schedules})

def schedule_create(request):
    if request.method == "POST":
        form = ScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.user = request.user
            schedule.save()
            return redirect("schedule_list")
    else:
        form = ScheduleForm()
    return render(request, "schedule_form.html", {"form": form})

def schedule_update(request, pk):
    schedule = get_object_or_404(Schedule, pk=pk, user=request.user)
    if request.method == "POST":
        form = ScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            form.save()
            return redirect("schedule_list")
    else:
        form = ScheduleForm(instance=schedule)
    return render(request, "schedule_form.html", {"form": form})

def schedule_delete(request, pk):
    schedule = get_object_or_404(Schedule, pk=pk, user=request.user)
    if request.method == "POST":
        schedule.delete()
        return redirect("schedule_list")
    return render(request, "schedule_confirm_delete.html", {"schedule": schedule})

def schedule_export_ics(request):
    schedules = Schedule.objects.filter(user=request.user) if request.user.is_authenticated else []

    response = HttpResponse(content_type="text/calendar; charset=utf-8")
    response['Content-Disposition'] = 'attachment; filename="schedule.ics"'

    response.write("BEGIN:VCALENDAR\r\n")
    response.write("VERSION:2.0\r\n")
    response.write("PRODID:-//MathEdu//Schedule Export//EN\r\n")

    today = timezone.now().date()

    weekday_map = {
        "mon": 0, "tue": 1, "wed": 2,
        "thu": 3, "fri": 4, "sat": 5, "sun": 6
    }

    for s in schedules:
        target_weekday = weekday_map[s.day_of_week]
        delta_days = (target_weekday - today.weekday()) % 7
        event_date = today + datetime.timedelta(days=delta_days)

        start_dt = datetime.datetime.combine(event_date, s.start_time)
        end_dt = datetime.datetime.combine(event_date, s.end_time)
        start_dt_utc = timezone.make_aware(start_dt).astimezone(timezone.utc)
        end_dt_utc = timezone.make_aware(end_dt).astimezone(timezone.utc)

        uid = f"{uuid.uuid4()}@mathedu"

        response.write("BEGIN:VEVENT\r\n")
        response.write(f"UID:{uid}\r\n")
        response.write(f"DTSTAMP:{timezone.now().strftime('%Y%m%dT%H%M%SZ')}\r\n")
        response.write(f"DTSTART:{start_dt_utc.strftime('%Y%m%dT%H%M%SZ')}\r\n")
        response.write(f"DTEND:{end_dt_utc.strftime('%Y%m%dT%H%M%SZ')}\r\n")
        response.write(f"SUMMARY:{s.get_subject_display()} - {s.get_grade_display()}\r\n")
        response.write(f"DESCRIPTION:Lịch học môn {s.get_subject_display()} lớp {s.get_grade_display()}\r\n")
        response.write("END:VEVENT\r\n")

    response.write("END:VCALENDAR\r\n")
    return response

# -------------------------------
# Lesson CRUD & Markdown render
# -------------------------------
def render_markdown(md_text):
    if not md_text:
        return ""
    return mark_safe(markdown2.markdown(
        md_text,
        extras=["fenced-code-blocks", "tables", "strike", "toc", "footnotes"]
    ))

def lesson_list(request):
    lessons = Lesson.objects.all().order_by('-created_at')
    subjects = Lesson.SUBJECT_CHOICES
    grades = Lesson.GRADE_CHOICES

    query = request.GET.get('q', '')
    subject = request.GET.get('subject', '')
    grade = request.GET.get('grade', '')

    if query:
        lessons = lessons.filter(title__icontains=query)
    if subject:
        lessons = lessons.filter(subject=subject)
    if grade:
        lessons = lessons.filter(grade=grade)

    context = {
        'lessons': lessons,
        'subjects': subjects,
        'grades': grades,
        'selected_subject': subject,
        'selected_grade': grade,
        'query': query,
    }
    return render(request, 'lessons_list.html', context)

def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    theory_html = render_markdown(lesson.theory_markdown)
    practice_html = render_markdown(lesson.practice_markdown)
    return render(request, 'lesson_detail.html', {
        'lesson': lesson,
        'theory_html': theory_html,
        'practice_html': practice_html
    })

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
