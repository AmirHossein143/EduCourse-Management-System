import logging

from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import SignUpForm


logger = logging.getLogger(__name__)


def signup(request):
    # کاربری که وارد شده، نیازی به ثبت‌نام دوباره ندارد.
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            # نقش و شماره تماس فیلدهای خود User هستند، پس کاربر با یک ذخیره ساخته می‌شود.
            user = form.save()
            # ساخت حساب را با شناسه کاربر ثبت می‌کند تا ثبت‌نام قابل پیگیری باشد.
            logger.info("Account created: user_id=%s role=%s", user.pk, user.role)
            login(request, user)
            messages.success(request, "ثبت‌نام با موفقیت انجام شد. خوش آمدید!")
            return redirect("home")
    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {"form": form})
