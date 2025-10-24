from django.core.management.base import BaseCommand
from django.utils import timezone
import datetime

from core.models import User, Subject, Grade, Schedule


class Command(BaseCommand):
    help = "Seed sample schedule data for testing"

    def handle(self, *args, **kwargs):
        user = User.objects.first()
        if not user:
            self.stdout.write(self.style.ERROR("❌ Không có user nào trong hệ thống. Hãy tạo user trước."))
            return

        grade, _ = Grade.objects.get_or_create(name="Lớp 11")

        subjects = {
            "Toán": Subject.objects.get_or_create(name="Toán")[0],
            "Văn": Subject.objects.get_or_create(name="Văn")[0],
            "Lý": Subject.objects.get_or_create(name="Vật lý")[0],
            "Hóa": Subject.objects.get_or_create(name="Hóa học")[0],
            "Anh": Subject.objects.get_or_create(name="Tiếng Anh")[0],
            "Sử": Subject.objects.get_or_create(name="Lịch sử")[0],
            "Địa": Subject.objects.get_or_create(name="Địa lý")[0],
        }

        timetable = [
            (0, "Toán", 7, 0, 9, 0),
            (0, "Văn", 13, 0, 15, 0),
            (1, "Lý", 7, 0, 9, 0),
            (1, "Anh", 13, 0, 15, 0),
            (2, "Hóa", 7, 0, 9, 0),
            (2, "Sử", 13, 0, 15, 0),
            (3, "Địa", 7, 0, 9, 0),
            (3, "Toán", 13, 0, 15, 0),
            (4, "Văn", 7, 0, 9, 0),
            (4, "Anh", 13, 0, 15, 0),
            (5, "Lý", 7, 0, 9, 0),
            (5, "Hóa", 13, 0, 15, 0),
        ]

        created_count = 0
        for day, subject_name, sh, sm, eh, em in timetable:
            obj, created = Schedule.objects.get_or_create(
                user=user,
                subject=subjects[subject_name],
                grade=grade,
                day_of_week=day,
                start_time=datetime.time(sh, sm),
                end_time=datetime.time(eh, em),
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"✅ Đã seed thời khóa biểu lớp 11. Tạo mới {created_count} bản ghi."))
