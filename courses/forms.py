from django import forms

from .models import Category, Course, Lesson


# ورودی تاریخ و ساعت مرورگر؛ format برای نمایش درست مقدار قبلی در فرم ویرایش است.
def datetime_input():
    return forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")


class CourseSearchForm(forms.Form):
    """فرم جستجو با متد GET؛ چون اطلاعاتی را تغییر نمی‌دهد."""

    q = forms.CharField(label="عنوان یا موضوع", required=False)
    category = forms.ModelChoiceField(
        label="موضوع",
        queryset=Category.objects.all(),
        required=False,
        empty_label="همه موضوع‌ها",
    )


class CourseForm(forms.ModelForm):
    """فرم تعریف و ویرایش دوره؛ مدرس در view از کاربر واردشده تعیین می‌شود."""

    class Meta:
        model = Course
        fields = ["title", "category", "description", "capacity", "start_time", "end_time", "price"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "start_time": datetime_input(),
            "end_time": datetime_input(),
        }


class LessonForm(forms.ModelForm):
    """فرم تعریف و ویرایش جلسه؛ دوره در view روی instance تنظیم می‌شود."""

    class Meta:
        model = Lesson
        fields = ["number", "title", "description", "start_time", "end_time"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "start_time": datetime_input(),
            "end_time": datetime_input(),
        }

    def clean_number(self):
        # فیلد course در فرم نیست، پس یکتایی شماره جلسه در همان دوره را خودمان بررسی می‌کنیم.
        number = self.cleaned_data["number"]
        same_number = Lesson.objects.filter(course=self.instance.course, number=number)
        if self.instance.pk:
            same_number = same_number.exclude(pk=self.instance.pk)
        if same_number.exists():
            raise forms.ValidationError("این شماره جلسه در این دوره قبلاً ثبت شده است.")
        return number
