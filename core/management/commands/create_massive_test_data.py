from django.core.management.base import BaseCommand
from django.utils import timezone
from pathlib import Path
from django.core.files import File
import random
import cv2
import numpy as np
from core.models import User, Lesson, Slide, Exercise, Exam, Progress, Submission, Notification, Schedule

class Command(BaseCommand):
    help = "Tạo dữ liệu test toàn bộ hệ thống với media thực tế (ảnh + video)"

    def create_dummy_video_with_text(self, path, lesson_title, duration=10, fps=24, width=640, height=480):
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(path), fourcc, fps, (width, height))
        total_frames = duration * fps
        for i in range(total_frames):
            frame = np.random.randint(0, 255, (height, width, 3), dtype=np.uint8)
            cv2.putText(frame, lesson_title, (50, height//2),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
            out.write(frame)
        out.release()

    def create_dummy_exercise_video(self, path, lesson_title, ex_number, duration=10, fps=24, width=500, height=400):
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(path), fourcc, fps, (width, height))
        total_frames = duration * fps
        for i in range(total_frames):
            frame = np.random.randint(0, 255, (height, width, 3), dtype=np.uint8)
            text = f"{lesson_title} - Bài tập {ex_number}"
            cv2.putText(frame, text, (20, height//2),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
            out.write(frame)
        out.release()

    def handle(self, *args, **options):
        self.stdout.write("⚡ Bắt đầu tạo dữ liệu test...")

        MEDIA_ROOT = Path("media_test")
        MEDIA_ROOT.mkdir(exist_ok=True)

        IMAGE_PATH = MEDIA_ROOT / "placeholder.png"
        if not IMAGE_PATH.exists():
            try:
                from PIL import Image, ImageDraw, ImageFont
                img = Image.new('RGB', (800, 600), color=(200, 200, 200))
                d = ImageDraw.Draw(img)
                try:
                    font = ImageFont.load_default()
                    d.text((10, 10), "Placeholder Image", fill=(0, 0, 0), font=font)
                except:
                    d.text((10, 10), "Placeholder Image", fill=(0, 0, 0))
                img.save(IMAGE_PATH)
            except ImportError:
                IMAGE_PATH.write_bytes(b"")

        # Users
        admin, _ = User.objects.get_or_create(username='admin', defaults={'role': 'admin', 'email': 'admin@example.com'})
        teachers = []
        for i in range(1, 11):
            t, _ = User.objects.get_or_create(
                username=f'teacher{i}',
                defaults={'role': 'teacher', 'full_name': f'Teacher {i}', 'email': f'teacher{i}@example.com'}
            )
            teachers.append(t)

        students = []
        for i in range(1, 51):
            s, _ = User.objects.get_or_create(
                username=f'student{i}',
                defaults={'role': 'student', 'grade_level': random.randint(6, 12),
                          'full_name': f'Student {i}', 'email': f'student{i}@example.com'}
            )
            students.append(s)

        # Lessons
        lessons = []
        for i in range(1, 51):
            lesson, _ = Lesson.objects.get_or_create(
                title=f"Bài học {i}",
                defaults={
                    'grade': str(random.randint(6, 12)),
                    'subject': random.choice(["toan", "ly", "hoa", "sinh", "van", "su", "dia", "anh", "tin"]),
                    'difficulty': random.choice(["easy", "medium", "hard"]),
                    'description_markdown': f"**Giới thiệu bài học {i}**",
                    'theory_markdown': f"Nội dung lý thuyết bài {i}",
                    'practice_markdown': f"Bài tập thực hành bài {i}",
                    'solution_markdown': f"Lời giải bài {i}",
                    'created_by': random.choice(teachers)
                }
            )
            lessons.append(lesson)

            # gán ảnh
            with IMAGE_PATH.open('rb') as f:
                lesson.image.save(f"lesson_{i}_img.png", File(f), save=True)

            # video bài học
            VIDEO_PATH = MEDIA_ROOT / f"lesson_{i}_video.mp4"
            if not VIDEO_PATH.exists():
                self.create_dummy_video_with_text(VIDEO_PATH, lesson.title)
            with VIDEO_PATH.open('rb') as f:
                lesson.video.save(f"lesson_{i}_video.mp4", File(f), save=True)

            # Slides
            for j in range(1, 4):
                Slide.objects.get_or_create(
                    lesson=lesson,
                    ggb_id=f"slide{i}{j}",
                    defaults={'caption': f"Slide minh họa {j}"}
                )

        # Exercises + video dummy
        for lesson in lessons:
            for k in range(1, 11):
                ex_type = random.choice(["short", "mcq", "numeric", "essay"])
                ex, _ = Exercise.objects.get_or_create(
                    lesson=lesson,
                    question_markdown=f"Bài tập {k} của {lesson.title}",
                    defaults={
                        'solution_markdown': f"Lời giải bài {k}",
                        'points': random.randint(1, 10),
                        'exercise_type': ex_type,
                        'options': ["A", "B", "C", "D"] if ex_type == "mcq" else None
                    }
                )

                # Video dummy bài tập
                VIDEO_EX_PATH = MEDIA_ROOT / f"lesson_{lesson.id}_ex_{k}.mp4"
                if not VIDEO_EX_PATH.exists():
                    self.create_dummy_exercise_video(VIDEO_EX_PATH, lesson.title, k)
                # gán ggb_id để test iframe
                ex.ggb_id = f"dummy_video_ex_{lesson.id}_{k}"
                ex.save()

        # Exams
        for lesson in lessons:
            exam, _ = Exam.objects.get_or_create(
                lesson=lesson,
                title=f"Kiểm tra {lesson.title}",
                defaults={'description': "Kiểm tra tổng hợp"}
            )
            lesson_exercises = list(lesson.exercises.all())
            if lesson_exercises:
                exam.exercises.set(random.sample(lesson_exercises, min(len(lesson_exercises), 3)))

        # Progress + Submission
        for student in students:
            for lesson in random.sample(lessons, random.randint(3, 6)):
                progress, _ = Progress.objects.get_or_create(
                    user=student,
                    lesson=lesson,
                    defaults={
                        'completed': random.choice([True, False]),
                        'score': random.randint(0, 10),
                        'attempts': random.randint(0, 3),
                        'last_attempt': timezone.now()
                    }
                )
                if random.random() > 0.2:
                    Submission.objects.get_or_create(
                        user=student,
                        lesson=lesson,
                        defaults={
                            'answers': {f"ex{i.id}": "Đáp án mẫu" for i in lesson.exercises.all()},
                            'score': random.randint(0, 10)
                        }
                    )

        # Notifications
        for student in students:
            Notification.objects.get_or_create(
                user=student,
                title="Thông báo mới",
                defaults={'message': "Bạn có bài học mới hôm nay!", 'notify_date': timezone.now()}
            )

        # Schedules
        days = ["mon", "tue", "wed", "thu", "fri"]
        for lesson in lessons:
            Schedule.objects.get_or_create(
                title=lesson.title,
                subject=lesson.subject,
                grade=lesson.grade,
                day_of_week=random.choice(days),
                defaults={'start_time': '08:00', 'end_time': '09:00', 'created_by': random.choice(teachers)}
            )

        self.stdout.write(self.style.SUCCESS("✅ Dữ liệu test lớn đã tạo xong!"))
