from django.core.management.base import BaseCommand
from core.models import Lesson, Exercise
from django.utils import timezone

class Command(BaseCommand):
    help = "Seed toàn bộ bài học 12 lớp, nhiều môn, kèm bài tập + đáp án"

    def handle(self, *args, **kwargs):
        # Xóa tất cả dữ liệu cũ (nếu muốn reset)
        Exercise.objects.all().delete()
        Lesson.objects.all().delete()

        grades = [str(i) for i in range(1, 13)]
        subjects = [
            ("toan", "Toán học"),
            ("van", "Ngữ văn"),
            ("anh", "Tiếng Anh"),
            ("ly", "Vật lý"),
            ("hoa", "Hóa học"),
            ("sinh", "Sinh học"),
            ("su", "Lịch sử"),
            ("dia", "Địa lý")
        ]

        lesson_count = 0
        exercise_count = 0

        for grade in grades:
            for subj_code, subj_name in subjects:
                # Tạo 3 bài học mẫu cho mỗi môn
                for i in range(1, 4):
                    lesson = Lesson.objects.create(
                        title=f"Bài học {i} - {subj_name} Lớp {grade}",
                        grade=grade,
                        subject=subj_code,
                        difficulty="medium",
                        theory_markdown=f"**Lý thuyết Bài {i} môn {subj_name} Lớp {grade}**\n\n- Đây là nội dung mẫu.\n- Công thức mẫu: $a^2 + b^2 = c^2$",
                        practice_markdown=f"**Bài tập Bài {i} môn {subj_name} Lớp {grade}**\n\n1. Tính giá trị của $x$ nếu $x + 5 = 10$.",
                        solution_markdown=f"**Đáp án Bài {i} môn {subj_name} Lớp {grade}**\n\n- $x = 10 - 5 = 5$"
                    )
                    lesson_count += 1

                    # Tạo 2 bài tập mẫu cho mỗi bài học
                    for j in range(1, 3):
                        exercise = Exercise.objects.create(
                            lesson=lesson,
                            question_markdown=f"Câu hỏi {j} của Bài {i} môn {subj_name} Lớp {grade}:\n- Tính $y$ nếu $y + {j} = {j*2}$",
                            solution_markdown=f"Đáp án: $y = {j*2} - {j} = {j}$",
                            points=1
                        )
                        exercise_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"✅ Seed thành công: {lesson_count} bài học, {exercise_count} bài tập."
        ))
