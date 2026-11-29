# ایمیج سایت جنگو برای اجرای پروژه با docker compose
FROM python:3.12-slim

# خروجی پایتون بدون بافر نمایش داده شود و فایل .pyc ساخته نشود.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
