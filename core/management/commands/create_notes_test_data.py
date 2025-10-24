from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Lesson, LessonNote
import random

class Command(BaseCommand):
    help = "Sinh dữ liệu ghi chú test cho mỗi user - mỗi bài học"

    SAMPLE_NOTES = [
        "Ghi chú: cần ôn lại phần công thức cơ bản.",
        "Điểm quan trọng: làm thêm bài tập ứng dụng.",
        "Nhớ xem lại video minh họa.",
        "Tập trung vào phần lý thuyết, khá khó.",
        "Cần hỏi thầy/cô về chỗ chưa rõ.",
        "Bài này dễ, nhưng cần luyện thêm.",
        "Tóm tắt: đọc lại định nghĩa + ví dụ.",
    ]

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Xóa toàn bộ ghi chú cũ trước khi tạo mới"
        )

    def handle(self, *args, **options):
        User = get_user_model()
        users = User.objects.all()
        lessons = Lesson.objects.all()

        if not users.exists() or not lessons.exists():
            self.stdout.write(self.style.ERROR("⚠️ Không có user hoặc bài học để tạo ghi chú."))
            return

        if options["reset"]:
            deleted, _ = LessonNote.objects.all().delete()
            self.stdout.write(self.style.WARNING(f"🗑 Đã xóa {deleted} ghi chú cũ."))

        count = 0
        for user in users:
            for lesson in lessons:
                note, created = LessonNote.objects.get_or_create(
                    user=user,
                    lesson=lesson,
                    defaults={"content": random.choice(self.SAMPLE_NOTES)}
                )
                if created:
                    count += 1

        self.stdout.write(self.style.SUCCESS(f"✅ Đã tạo {count} ghi chú test."))
