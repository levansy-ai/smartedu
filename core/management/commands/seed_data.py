from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Seed initial Features, Lessons, Exercises, Subjects, Grades'

    def handle(self, *args, **options):
        from core.models import Feature, Lesson, Exercise, Grade, Subject

        # Grades
        grades = []
        for i in range(1, 13):
            g, _ = Grade.objects.get_or_create(
                name=f'Lớp {i}',
                min_level=i,
                max_level=i,
                color_class='grade-color'
            )
            grades.append(g)

        # Subjects
        subjects_data = ['Toán', 'Vật lý', 'Hóa học', 'Sinh học', 'Ngữ văn', 'Lịch sử', 'Địa lý']
        subjects = []
        for name in subjects_data:
            s, _ = Subject.objects.get_or_create(name=name, icon='icon', color_class='subject-color')
            subjects.append(s)

        # Features
        Feature.objects.get_or_create(title='Video bài giảng', icon='video', description='Hỗ trợ video')
        Feature.objects.get_or_create(title='Bài tập', icon='exercise', description='Hỗ trợ bài tập')
        Feature.objects.get_or_create(title='Markdown & MathJax', icon='math', description='Soạn Markdown + MathJax')

        # Lessons
        lessons = []
        for grade in grades:
            for subject in subjects:
                lesson, _ = Lesson.objects.get_or_create(
                    title=f'Bài học {subject.name} lớp {grade.name}',
                    grade=grade,
                    subject=subject,
                    theory_markdown=f'<h2>{subject.name} lớp {grade.name}</h2><p>Nội dung mẫu...</p>',
                    #theory_markdown=f'# {subject.name} lớp {grade.name}\n\nNội dung mẫu bằng Markdown',
                )
                lessons.append(lesson)

        # Exercises
        for lesson in lessons:
            for i in range(1, 4):
                Exercise.objects.get_or_create(
                    lesson=lesson,
                    practice_markdown=f'### Câu hỏi {i} cho {lesson.title}\nTính đạo hàm của x^{i}',
                    solution_markdown=f'**Đáp án:** {i}*x^{i-1}',
                    points=i
                )
