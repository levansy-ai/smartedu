from django.core.management.base import BaseCommand
from django.utils import timezone
from pathlib import Path
from django.core.files import File
import random

from core.models import User, Lesson, Slide, Exercise, Exam, Progress, Submission, Notification, Schedule

class Command(BaseCommand):
    help = "Tạo dữ liệu test toàn bộ hệ thống, có media placeholder"

    def handle(self, *args, **options):
        self.stdout.write("⚡ Bắt đầu tạo dữ liệu test...")

        MEDIA_ROOT = Path("media_test")
        MEDIA_ROOT.mkdir(exist_ok=True)

        IMAGE_PATH = MEDIA_ROOT / "placeholder.png"
        VIDEO_PATH = MEDIA_ROOT / "placeholder.mp4"

        # tạo placeholder image
        if not IMAGE_PATH.exists():
            try:
                from PIL import Image, ImageDraw, ImageFont
                img = Image.new('RGB', (800, 600), color=(200, 200, 200))
                d = ImageDraw.Draw(img)
                try:
                    font = ImageFont.load_default()
                    d.text((10,10), "Placeholder Image", fill=(0,0,0), font=font)
                except:
                    d.text((10,10), "Placeholder Image", fill=(0,0,0))
                img.save(IMAGE_PATH)
            except ImportError:
                IMAGE_PATH.write_bytes(b"")

        # tạo placeholder video
        if not VIDEO_PATH.exists():
            VIDEO_PATH.write_bytes(b"\x00"*1024)

        # Users
        admin, _ = User.objects.get_or_create(username='admin', defaults={'role':'admin', 'email':'admin@example.com'})
        teachers = []
        for i in range(1,6):
            t, _ = User.objects.get_or_create(
                username=f'teacher{i}',
                defaults={'role':'teacher', 'full_name':f'Teacher {i}', 'email':f'teacher{i}@example.com'}
            )
            teachers.append(t)

        students = []
        for i in range(1,21):
            s, _ = User.objects.get_or_create(
                username=f'student{i}',
                defaults={'role':'student', 'grade_level':random.randint(6,12), 'full_name':f'Student {i}', 'email':f'student{i}@example.com'}
            )
            students.append(s)

        # Lessons + media + slides
        lessons = []
        for i in range(1,11):
            lesson, _ = Lesson.objects.get_or_create(
                title=f"Bài học {i}",
                defaults={
                    'grade': str(random.randint(6,12)),
                    'subject': random.choice(["toan","ly","hoa","sinh","van","su","dia","anh","tin"]),
                    'difficulty': random.choice(["easy","medium","hard"]),
                    'description_markdown': f"**Giới thiệu bài học {i}**",
                    'theory_markdown': f"Nội dung lý thuyết bài {i}",
                    'practice_markdown': f"Bài tập thực hành bài {i}",
                    'solution_markdown': f"Lời giải bài {i}",
                    'created_by': random.choice(teachers)
                }
            )
            lessons.append(lesson)

            with IMAGE_PATH.open('rb') as f:
                lesson.image.save(f"lesson_{i}_img.png", File(f), save=True)
            with VIDEO_PATH.open('rb') as f:
                lesson.video.save(f"lesson_{i}_video.mp4", File(f), save=True)

            for j in range(1,3):
                Slide.objects.get_or_create(
                    lesson=lesson,
                    ggb_id=f"slide{i}{j}",
                    defaults={'caption':f"Slide minh họa {j}"}
                )

        # Exercises
        for lesson in lessons:
            for k in range(1,6):
                ex_type = random.choice(["short","mcq","numeric","essay"])
                Exercise.objects.get_or_create(
                    lesson=lesson,
                    question_markdown=f"Bài tập {k} của {lesson.title}",
                    defaults={
                        'solution_markdown': f"Lời giải bài {k}",
                        'points': random.randint(1,10),
                        'exercise_type': ex_type,
                        'options': ["A","B","C","D"] if ex_type=="mcq" else None,
                        'ggb_id': f"ggb{lesson.id}{k}" if random.random() > 0.5 else None
                    }
                )

        # Exams
        for lesson in lessons:
            exam, _ = Exam.objects.get_or_create(
                lesson=lesson,
                title=f"Kiểm tra {lesson.title}",
                defaults={'description':"Kiểm tra tổng hợp"}
            )
            lesson_exercises = list(lesson.exercises.all())
            if lesson_exercises:
                exam.exercises.set(random.sample(lesson_exercises, min(len(lesson_exercises),3)))

        # Progress + Submission
        for student in students:
            for lesson in random.sample(lessons, random.randint(2,4)):
                progress, _ = Progress.objects.get_or_create(
                    user=student,
                    lesson=lesson,
                    defaults={
                        'completed':random.choice([True,False]),
                        'score':random.randint(0,10),
                        'attempts':random.randint(0,3),
                        'last_attempt':timezone.now()
                    }
                )
                if random.random() > 0.2:
                    Submission.objects.get_or_create(
                        user=student,
                        lesson=lesson,
                        defaults={
                            'answers':{f"ex{i.id}":"Đáp án mẫu" for i in lesson.exercises.all()},
                            'score':random.randint(0,10)
                        }
                    )

        # Notifications
        for student in students:
            Notification.objects.get_or_create(
                user=student,
                title="Thông báo mới",
                defaults={'message':"Bạn có bài học mới hôm nay!", 'notify_date':timezone.now()}
            )

        # Schedules
        days = ["mon","tue","wed","thu","fri"]
        for lesson in lessons:
            Schedule.objects.get_or_create(
                title=lesson.title,
                subject=lesson.subject,
                grade=lesson.grade,
                day_of_week=random.choice(days),
                defaults={'start_time':'08:00','end_time':'09:00','created_by':random.choice(teachers)}
            )

        self.stdout.write(self.style.SUCCESS("✅ Dữ liệu test toàn bộ hệ thống đã tạo xong!"))
