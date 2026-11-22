from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class SignUpForm(UserCreationForm):
    """فرم ثبت‌نام: اطلاعات User به همراه نقش و شماره تماس برای Profile."""

    first_name = forms.CharField(label="نام", max_length=150)
    last_name = forms.CharField(label="نام خانوادگی", max_length=150)
    email = forms.EmailField(label="ایمیل")
    role = forms.ChoiceField(label="نقش", choices=Profile.ROLE_CHOICES)
    phone = forms.CharField(label="شماره تماس", max_length=15, required=False)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email"]

    def save(self, commit=True):
        # ابتدا کاربر ذخیره می‌شود و سپس پروفایل او ساخته می‌شود.
        user = super().save(commit=commit)
        if commit:
            Profile.objects.create(
                user=user,
                role=self.cleaned_data["role"],
                phone=self.cleaned_data["phone"],
            )
        return user
