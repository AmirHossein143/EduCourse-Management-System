from django.contrib import messages
from django.contrib.auth import login
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import SignUpForm


def signup(request):
    # کاربری که وارد شده، نیازی به ثبت‌نام دوباره ندارد.
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            # ساخت User و Profile با هم انجام می‌شود؛ اگر یکی خطا بدهد، هیچ‌کدام ذخیره نمی‌شود.
            with transaction.atomic():
                user = form.save()
            login(request, user)
            messages.success(request, "ثبت‌نام با موفقیت انجام شد. خوش آمدید!")
            return redirect("home")
    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {"form": form})
