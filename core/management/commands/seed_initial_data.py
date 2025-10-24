# core/management/commands/seed_initial_data.py
from django.core.management.base import BaseCommand
from django.utils import timezone

class Command(BaseCommand):
    help = 'Seed initial data for Features, Lessons, Exercises'

    def handle(self, *args, **options):
        # Lazy import để tránh circular import
        from core.models import Feature, Grade, Subject, Topic, Lesson, Exercise, MediaFile
        from django.contrib.auth import get_user_model

        User = get_user_model()

        self.stdout.write("Seeding initial data...")

        # --- Seed Features ---
        features = [
            {'title': 'Học trực tuyến', 'description': 'Học mọi lúc mọi nơi', 'icon': 'fa-laptop'},
            {'title': 'Bài tập tự động', 'description': 'Hệ thống chấm điểm tự động', 'icon': 'fa-tasks'},
            {'title': 'Thống kê tiến độ', 'description': 'Theo dõi kết quả học tập', 'icon': 'fa-chart-line'},
        ]
        for f in features:
            obj, created = Feature.objects.get_or_create(title=f['title'], defaults=f)
            if created:
                self.stdout.write(f"Feature created: {obj.title}")

        # --- Seed Grades (Lớp 1–12) ---
        grades = []
        for i in range(1, 13):
            grade, created = Grade.objects.get_or_create(
                name=f"Lớp {i}",
                defaults={'description': f"Khối lớp {i}", 'color_class': 'grade-default', 'min_level': i, 'max_level': i}
            )
            grades.append(grade)
            if created:
                self.stdout.write(f"Grade created: {grade.name}")

        # --- Seed Subjects ---
        subjects_data = [
            {'name': 'Toán', 'icon': 'fa-square-root-alt', 'color_class': 'subject-math'},
            {'name': 'Văn', 'icon': 'fa-book', 'color_class': 'subject-literature'},
            {'name': 'Tiếng Anh', 'icon': 'fa-language', 'color_class': 'subject-english'},
        ]
        subjects = []
        for s in subjects_data:
            subject, created = Subject.objects.get_or_create(name=s['name'], defaults=s)
            subjects.append(subject)
            if created:
                self.stdout.write(f"Subject created: {subject.name}")

        # --- Seed Topics (mỗi môn) ---
        topics_data = {
            'Toán': ['Số học', 'Đại số', 'Hình học', 'Giải tích'],
            'Văn': ['Văn học cổ điển', 'Văn học hiện đại', 'Tập làm văn'],
            'Tiếng Anh': ['Ngữ pháp', 'Từ vựng', 'Đọc hiểu']
        }
        for subject in subjects:
            for t_name in topics_data.get(subject.name, []):
                topic, created = Topic.objects.get_or_create(subject=subject, name=t_name)
                if created:
                    self.stdout.write(f"Topic created: {topic.name} ({subject.name})")

        # --- Seed Lessons mẫu ---
        sample_content_html = """
            <h2>Giới thiệu về đạo hàm</h2>
            <p>Đạo hàm của hàm số f(x) là giới hạn:</p>
            <p>$$f'(x) = \\lim_{h \\to 0} \\frac{f(x+h)-f(x)}{h}$$</p>
        """
        sample_content_md = """
## Giới thiệu về đạo hàm
Đạo hàm của hàm số f(x) là giới hạn:

$$f'(x) = \\lim_{h \\to 0} \\frac{f(x+h)-f(x)}{h}$$
"""
        lessons = []
        for grade in grades:
            for subject in subjects:
                lesson_title = f"{subject.name} Lớp {grade.name[-2:]}"
                lesson, created = Lesson.objects.get_or_create(
                    title=lesson_title,
                    grade=grade,
                    subject=subject,
                    defaults={
                        'difficulty': 'medium',
                        'duration_minutes': 30,
                        'content_html': sample_content_html,
                        'content_markdown': sample_content_md
                    }
                )
                lessons.append(lesson)
                if created:
                    self.stdout.write(f"Lesson created: {lesson.title}")

        # --- Seed Exercise mẫu cho mỗi Lesson ---
        for lesson in lessons:
            ex_title = f"Câu hỏi mẫu cho {lesson.title}"
            exercise, created = Exercise.objects.get_or_create(
                lesson=lesson,
                question_markdown="**Tính đạo hàm:** $$f(x)=x^2$$",
                defaults={
                    'solution_markdown': "**Giải:** $$f'(x)=2x$$",
                    'points': 1
                }
            )
            if created:
                self.stdout.write(f"Exercise created for lesson: {lesson.title}")

        self.stdout.write("Seeding completed successfully!")
