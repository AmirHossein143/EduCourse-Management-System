from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class SignUpForm(UserCreationForm):
    """فرم ثبت‌نام: نقش و شماره تماس فیلدهای خود مدل User هستند."""

    first_name = forms.CharField(label="نام", max_length=150)
    last_name = forms.CharField(label="نام خانوادگی", max_length=150)
    email = forms.EmailField(label="ایمیل")
    # در مدل، نقش مدیر سایت می‌تواند خالی باشد؛ ولی در فرم ثبت‌نام انتخاب نقش اجباری است.
    # گزینه خالی اول باعث می‌شود کاربر خودش نقش را انتخاب کند.
    role = forms.ChoiceField(label="نقش", choices=[("", "انتخاب کنید")] + User.ROLE_CHOICES)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "first_name", "last_name", "email", "role", "phone"]
