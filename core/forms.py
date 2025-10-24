# core/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Progress, UserRole

class CustomUserCreationForm(UserCreationForm):
    role = forms.ChoiceField(choices=UserRole.choices, label="Vai trò")
    grade_level = forms.IntegerField(label="Khối lớp", required=False, min_value=1, max_value=12)
    full_name = forms.CharField(label="Họ và tên", max_length=100, required=True)
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'full_name', 'role', 'grade_level', 'password1', 'password2')

class LoginForm(forms.Form):
    username = forms.CharField(label="Tên đăng nhập")
    password = forms.CharField(label="Mật khẩu", widget=forms.PasswordInput)
    remember_me = forms.BooleanField(label="Ghi nhớ đăng nhập", required=False)

class ProgressForm(forms.ModelForm):
    class Meta:
        model = Progress
        fields = ['completed', 'score', 'attempts']
        widgets = {
            'score': forms.NumberInput(attrs={'min': 0, 'max': 100, 'step': 0.1}),
            'attempts': forms.NumberInput(attrs={'min': 0}),
        }

from .models import Schedule

class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ["subject", "grade", "day_of_week", "start_time", "end_time"]

from django import forms
from .models import Lesson


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ["title", "grade", "subject", "difficulty", "theory_markdown", "practice_markdown"]

        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "grade": forms.TextInput(attrs={"class": "form-control"}),
            "subject": forms.TextInput(attrs={"class": "form-control"}),
            "difficulty": forms.Select(attrs={"class": "form-select"}),
            "theory_markdown": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
            "practice_markdown": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
        }
    

    from django import forms
from .models import Exam, Submission, Notification

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ["lesson", "title", "description"]

from django import forms
from .models import Submission


from django import forms
from .models import Submission

class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['file', 'answers']
        widgets = {
            'answers': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Nhập câu trả lời tại đây...'}),
        }
        labels = {
            'file': 'Tệp đính kèm',
            'answers': 'Câu trả lời',
        }


class NotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = ["user", "title", "message", "notify_date", "is_read"]


from django import forms
from .models import LessonNote

class LessonNoteForm(forms.ModelForm):
    class Meta:
        model = LessonNote
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={
                "rows": 10,
                "class": "form-control",
                "placeholder": "✍️ Viết ghi chú của bạn ở đây..."
            })
        }


