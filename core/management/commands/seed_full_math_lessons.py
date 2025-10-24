from django.core.management.base import BaseCommand
from core.models import Lesson, Exercise
from django.utils import timezone

class Command(BaseCommand):
    help = "Seed toàn bộ bài học 12 lớp, nhiều môn, kèm bài tập + đáp án"

    def handle(self, *args, **kwargs):
        # Xóa tất cả dữ liệu cũ (nếu muốn reset)
        Exercise.objects.all().delete()
        Lesson.objects.all().delete()
        # Danh sách lớp
        grades = [str(i) for i in range(1, 13)]
        # Nội dung bài học mẫu (theory, practice, solution)
        theory_template = """
        # Giới hạn của hàm số lớp {grade}

        ## 1. Định nghĩa
        Cho hàm số $f(x)$, ta nói rằng $f(x)$ có giới hạn $L$ khi $x$ tiến tới $a$ nếu:
        $$
        \\lim_{{x \\to a}} f(x) = L
        $$

        ## 2. Ví dụ cơ bản
        - $\\lim_{{x \\to 0}} \\frac{{\\sin x}}{{x}} = 1$
        - $\\lim_{{x \\to 0}} (1 + x)^{{1/x}} = e$
        - $\\lim_{{x \\to \\infty}} \\frac{{1}}{{x}} = 0$
        """
                                        
        practice_template = """
        # Bài tập Giới hạn lớp {grade}

        1. $\\lim_{{x \\to 0}} \\frac{{\\sin 5x}}{{x}}$
        2. $\\lim_{{x \\to 0}} \\frac{{1 - \\cos 3x}}{{x^2}}$
        3. $\\lim_{{x \\to \\infty}} \\frac{{2x^2 + 3x}}{{5x^2 - x}}$
        """

        solution_template = """
        # Đáp án lớp {grade}
                                                                
        1. $\\lim_{{x \\to 0}} \\frac{{\\sin 5x}}{{x}} = 5$
        2. $\\lim_{{x \\to 0}} \\frac{{1 - \\cos 3x}}{{x^2}} = \\frac{{9}}{{2}}$
        3. $\\lim_{{x \\to \\infty}} \\frac{{2x^2 + 3x}}{{5x^2 - x}} = \\frac{{2}}{{5}}$
        """

        # Xóa các Lesson cũ để tránh trùng
        Lesson.objects.all().delete()
        Exercise.objects.all().delete()

        # Tạo từng bài học + bài tập
        for grade in grades:
            lesson = Lesson.objects.create(
            title=f"Giới hạn của hàm số lớp {grade}",
            grade=grade,
            subject="toan",
            difficulty="medium",
            theory_markdown=theory_template.format(grade=grade),
            practice_markdown=practice_template.format(grade=grade),
            solution_markdown=solution_template.format(grade=grade)
            )

            # Tạo Exercise cho từng bài tập
            Exercise.objects.create(
            lesson=lesson,
            question_markdown=f"Tính giới hạn: $\\lim_{{x \\to 0}} \\frac{{\\sin 5x}}{{x}}$",
            solution_markdown="$\\lim_{x \\to 0} \\frac{\\sin 5x}{x} = 5$",
            points=1
            )
            Exercise.objects.create(
            lesson=lesson,
            question_markdown=f"Tính giới hạn: $\\lim_{{x \\to 0}} \\frac{{1 - \\cos 3x}}{{x^2}}$",
            solution_markdown="$\\lim_{x \\to 0} \\frac{1 - \\cos 3x}{x^2} = \\frac{9}{2}$",
            points=1
            )
            Exercise.objects.create(
            lesson=lesson,
            question_markdown=f"Tính giới hạn: $\\lim_{{x \\to \\infty}} \\frac{{2x^2 + 3x}}{{5x^2 - x}}$",
            solution_markdown="$\\lim_{x \\to \\infty} \\frac{2x^2 + 3x}{5x^2 - x} = \\frac{2}{5}$",
            points=1
            )

        print("✅ Seed 12 bài học lớp 1 → 12 + bài tập hoàn tất!")
