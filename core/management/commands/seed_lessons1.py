# core/management/commands/seed_lessons.py
from django.core.management.base import BaseCommand
from core.models import Grade, Subject, Topic, Lesson
from django.contrib.auth import get_user_model


User = get_user_model()

class Command(BaseCommand):
    help = "Seed Grades, Subjects, Topics, and sample Lessons"

    def handle(self, *args, **options):
        self.stdout.write("Seeding Grades...")
        grades = []
        for i in range(1, 13):
            g, created = Grade.objects.get_or_create(
                name=f"Lớp {i}", min_level=i, max_level=i
            )
            grades.append(g)

        self.stdout.write("Seeding Subjects...")
        subject_names = ["Toán", "Lý", "Hóa", "Sinh", "Ngữ Văn", "Anh văn", "Lịch sử", "Địa lý", "IC3",
                         "CHAOCO", "Khoa học tự nhiên", "Công nghệ", "Ngoại ngữ", "Mĩ thuật", "NN2-Trung", "Tin học", "Âm nhạc", "Giáo dục công dân"
                         "KNTH Toán", "KNTH Anh", "KNTH Văn", "KNS", "TABT", "HĐTN2", "HĐTN3", "Giáo dục thể chất", "Giáo dục địa phương", "STEAM" ]
        subjects = []
        for name in subject_names:
            s, created = Subject.objects.get_or_create(name=name)
            subjects.append(s)

        self.stdout.write("Seeding Topics...")
        topic_map = {
            "Toán": ["Số học", "Đại số", "Hình học"],
            "Lý": ["Cơ học", "Nhiệt học", "Quang học"],
            "Hóa": ["Hóa hữu cơ", "Hóa vô cơ", "Hóa phân tích"],
            "Sinh": ["Sinh học tế bào", "Di truyền học", "Sinh thái học"],
            "Văn": ["Văn học cổ điển", "Văn học hiện đại", "Ngữ pháp"],
            "Anh": ["Ngữ pháp", "Từ vựng", "Kỹ năng đọc"],
            "Sử": ["Lịch sử Việt Nam", "Lịch sử Thế giới", "Lịch sử Cận đại"],
            "Địa": ["Địa lý Việt Nam", "Địa lý Thế giới", "Khí hậu"]
        }

        for subj in subjects:
            for topic_name in topic_map.get(subj.name, []):
                Topic.objects.get_or_create(subject=subj, name=topic_name)

        self.stdout.write("Seeding sample Lessons...")
        for grade in grades:
            for subj in subjects:
                topics = Topic.objects.filter(subject=subj)
                for topic in topics:
                    lesson_title = f"Bài học mẫu {topic.name} - {grade.name}"
                    lesson_content_md = f"# {lesson_title}\n\nNội dung Markdown mẫu cho {topic.name}.\n\nCông thức mẫu: $E=mc^2$"
                    Lesson.objects.get_or_create(
                        title=lesson_title,
                        grade=grade,
                        subject=subj,
                        theory_markdown=lesson_content_md
                    )

        self.stdout.write(self.style.SUCCESS("Seeding completed successfully!"))
