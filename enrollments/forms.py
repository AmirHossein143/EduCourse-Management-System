from django import forms

from .models import Enrollment


class GradeForm(forms.ModelForm):
    """فرم ثبت نمره و ارزیابی دانشجو توسط مدرس."""

    class Meta:
        model = Enrollment
        fields = ["grade", "evaluation"]
        widgets = {
            "grade": forms.NumberInput(attrs={"step": "0.25", "min": "0", "max": "20"}),
            "evaluation": forms.Textarea(attrs={"rows": 4}),
        }
        help_texts = {"grade": "نمره بین ۰ تا ۲۰؛ برای ثبت نکردن نمره خالی بگذارید."}
