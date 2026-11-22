# سامانه مدیریت دوره‌های آموزشی — فاز دوم

پروژه درس برنامه‌نویسی وب، موضوع «مدیریت دوره‌های آموزشی» (بند ۳.۸ فایل پروژه).

- **فاز اول:** تعریف اپ‌ها، فرایندها و مدل‌ها.
- **فاز دوم:** viewها، URLها، templateها، فرم‌ها و داده آزمایشی. مدرس و دانشجو از طریق صفحه‌های سایت ثبت‌نام و وارد می‌شوند؛ مدرس دوره و جلسه تعریف می‌کند و نمره ثبت می‌کند؛ دانشجو دوره‌ها را جستجو می‌کند و در آن‌ها ثبت‌نام می‌کند.

## فایل‌های مهم فاز دوم

- [گزارش فاز دوم: URLها، viewها، فرم‌ها، templateها و داده آزمایشی](docs/phase2.md)
- viewها: [accounts](accounts/views.py)، [courses](courses/views.py)، [enrollments](enrollments/views.py)
- فرم‌ها: [accounts](accounts/forms.py)، [courses](courses/forms.py)، [enrollments](enrollments/forms.py)
- [قالب پایه سایت](templates/base.html)
- [دستور ورود داده آزمایشی](courses/management/commands/seed_data.py)
- [بکاپ PostgreSQL فاز دوم با داده آزمایشی](backups/phase2.sql)

## فایل‌های مهم فاز اول

- [نمودارهای فرآیند به‌صورت تصویری و قابل چاپ](docs/process-diagrams/process-diagrams.html) و [نسخه PDF آماده تحویل](output/pdf/educourse-phase1-diagrams-checked.pdf).

- [گزارش فاز اول و نمودار فرایندها](docs/phase1.md)؛ نمودارهای Mermaid را در GitHub یا Markdown Preview نسخه‌های جدید VS Code ببینید. در ویرایشگر متنی فقط کد نمودارها دیده می‌شود.
- [مدل پروفایل](accounts/models.py)
- [مدل موضوع، دوره و جلسه](courses/models.py)
- [مدل ثبت‌نام و نمره](enrollments/models.py)
- [بکاپ PostgreSQL فاز اول](backups/phase1.sql)

## ابزارهای لازم

- Python 3.10 تا 3.14 (اینجا با Python 3.12 اجرا شده است؛ Python 3.14 نیز با نسخه‌های فعلی وابستگی‌ها سازگار است).
- Django 5.2.18؛ نسخه 5.2 برای هماهنگی با اسلاید مدل‌ها و مثال‌های کلاس انتخاب شده است.
- PostgreSQL 16؛ در این پروژه از SQLite استفاده نمی‌شود.
- Docker و Docker Compose فقط برای روش ساده اجرای دیتابیس؛ اگر PostgreSQL نصب دارید، Docker لازم نیست.

## راه‌اندازی

دستورها را در پوشه‌ای اجرا کنید که `manage.py` در آن است.

```bash
python -m venv .venv
```

فعال کردن محیط در لینوکس و مک:

```bash
source .venv/bin/activate
```

در PowerShell ویندوز:

```powershell
.venv\Scripts\Activate.ps1
```

سپس:

```bash
python -m pip install -r requirements.txt
```

از فایل `.env.example` یک کپی با نام `.env` بسازید. در لینوکس و مک:

```bash
cp .env.example .env
```

در PowerShell:

```powershell
Copy-Item .env.example .env
```

داخل `.env`، مقدار `DB_PASSWORD` را با رمز دیتابیس محلی خود و `DJANGO_SECRET_KEY` را با یک رشته تصادفی جایگزین کنید. برای ساخت رشته تصادفی:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

این فایل محلی است و نباید وارد گیت شود. تنظیمات فعلی برای توسعه هستند.

برای اجرای محلی با `runserver`، مقدار `DJANGO_DEBUG=True` را نگه دارید تا فایل‌های static، از جمله CSS و JavaScript ادمین، سرو شوند. در استقرار واقعی باید `DEBUG=False` باشد و سرو فایل‌های static جداگانه تنظیم شود.

### روش اول: دیتابیس با Docker

```bash
docker compose up -d --wait db
```

این دستور کاربر و دیتابیس را با مقادیر `.env` می‌سازد و منتظر آماده شدن PostgreSQL می‌ماند. داده‌ها در volume نگهداری می‌شوند. بعد از اولین اجرا، تغییر رمز در `.env` رمز کاربر داخل دیتابیس را تغییر نمی‌دهد؛ برای تغییر رمز باید از خود PostgreSQL استفاده کنید.

### روش دوم: PostgreSQL نصب‌شده

در pgAdmin یا ابزار مدیریت PostgreSQL، یک کاربر و یک دیتابیس متعلق به همان کاربر بسازید و نام، رمز، میزبان و پورت را در `.env` وارد کنید. مثلاً در `psql` با حساب مدیر:

```sql
CREATE USER educourse;
\password educourse
CREATE DATABASE educourse OWNER educourse;
```

دستور `\password` رمز را تعاملی می‌گیرد. برای اجرای تست‌های دیتابیسی در فازهای بعد ممکن است لازم باشد به کاربر اجازه ساخت دیتابیس بدهید؛ برای اجرای عادی پروژه لازم نیست.

### ساخت جدول‌ها و اجرای پروژه

```bash
python manage.py migrate
python manage.py check
python manage.py seed_data
python manage.py runserver
```

دستور `seed_data` داده‌های آزمایشی را وارد می‌کند: سه موضوع، دو مدرس (`teacher1` و `teacher2`)، سه دانشجو (`student1` تا `student3`)، چهار دوره با جلسه‌ها و چند ثبت‌نام. رمز همه این کاربرها `educourse1234` است. اجرای دوباره دستور، داده تکراری نمی‌سازد.

سپس صفحه اصلی سرور توسعه (`http://127.0.0.1:8000/`) را باز کنید و با یکی از حساب‌های آزمایشی وارد شوید، یا از صفحه «ثبت‌نام» یک حساب مدرس یا دانشجو بسازید. پروفایل و نقش کاربر هنگام ثبت‌نام در سایت خودکار ساخته می‌شود.

| کاربر | کارهایی که می‌توان امتحان کرد |
| --- | --- |
| `teacher1` | «دوره‌های من»، تعریف و ویرایش دوره، افزودن جلسه، دیدن دانشجوها و ثبت نمره |
| `student1` | جستجوی دوره، ثبت‌نام در دوره، «دوره‌های ثبت‌نامی من» و دیدن نمره؛ دوره «HTML و CSS مقدماتی» پر است |

برای پنل مدیریت (`/admin/`) و افزودن موضوع جدید، یک حساب superuser بسازید:

```bash
python manage.py createsuperuser
```

نقش مدرس یا دانشجو با مجوز ادمین فرق دارد. حساب superuser پروفایل ندارد؛ در سایت فقط صفحه‌های عمومی و لینک پنل مدیریت را می‌بیند. موضوع‌ها فقط از پنل مدیریت اضافه می‌شوند.

## بررسی مدل‌ها

```bash
python manage.py check --database default
python manage.py makemigrations --check --dry-run
python manage.py showmigrations
```

اعتبارسنجی مقدارها در ادمین انجام می‌شود. اگر در shell داده می‌سازید، قبل از `save()`، متد `full_clean()` را صدا بزنید؛ خود `save()` آن را اجرا نمی‌کند. یکتایی ثبت‌نام و شماره جلسه علاوه بر اعتبارسنجی، در دیتابیس هم اعمال می‌شود.

## بکاپ دیتابیس

### بکاپ فاز دوم

فایل `backups/phase2.sql` بکاپ دیتابیس فاز دوم است و جدول‌ها، داده‌های آزمایشی `seed_data` و اطلاعات داخلی Django را دارد. حساب مدیر سایت، sessionها و تاریخچه پنل مدیر در آن نیست. این فایل با PostgreSQL 18 ساخته شده است؛ برای بازیابی، از کلاینت `psql` نسخه 18 استفاده کنید. بازیابی آن روی PostgreSQL 16 (کانتینر Docker) آزموده نشده است.

بازیابی در یک دیتابیس **خالی**، مثل روش بکاپ فاز اول در ادامه، فقط با نام فایل `phase2.sql`:

```bash
psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 5432 -U educourse -d educourse -f backups/phase2.sql
python manage.py migrate
```

راه ساده‌تر برای رسیدن به همین داده‌ها روی یک دیتابیس خالی، اجرای `migrate` و سپس `seed_data` است.

### بکاپ فاز اول

فایل `backups/phase1.sql` بکاپ دیتابیس فاز اول است؛ جدول‌های پروژه و اطلاعات داخلی migrationها و مجوزهای Django را دارد، ولی کاربر، رمز یا داده شخصی ندارد. برای ساخت یک دیتابیس تازه، روش پیشنهادی `migrate` است.

برای ساخت بکاپ کامل از دیتابیس خودتان با Docker، فایل را داخل کانتینر بسازید و سپس کپی کنید. این روش در PowerShell ویندوز و لینوکس و مک قابل استفاده است:

```bash
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f /tmp/educourse.dump'
docker compose cp db:/tmp/educourse.dump backups/educourse.dump
```

در Windows PowerShell 5.1 و PowerShell قدیمی‌تر از 7.4، هدایت خروجی باینری با `>` می‌تواند بکاپ `-Fc` را خراب کند. از نسخه 7.4 به بعد، خروجی برنامه‌های native به صورت بایت حفظ می‌شود؛ دستورهای بالا به این تفاوت نسخه‌ها وابسته نیستند.

این بکاپ ممکن است شامل حساب‌ها و داده‌های شخصی باشد، پس به صورت پیش‌فرض از گیت کنار گذاشته شده است. برای تحویل فاز یک، بکاپ بدون داده کاربری در مخزن قرار دارد.

بازیابی بکاپ فاز اول در یک دیتابیس **خالی** با Docker (پس از راه‌اندازی سرویس `db`):

```bash
docker compose cp backups/phase1.sql db:/tmp/phase1.sql
docker compose exec -T db sh -c 'psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /tmp/phase1.sql'
python manage.py migrate
```

این روش در PowerShell نیز کار می‌کند و به ورودی `<` نیاز ندارد. فایل `phase1.sql` شامل دستورهای مخصوص `psql` مانند `\restrict` و داده‌های `COPY ... FROM stdin` است؛ آن را با Query Tool در pgAdmin اجرا نکنید. برای PostgreSQL 16، از کلاینت به‌روز `psql` (حداقل 16.10) استفاده کنید تا `\restrict` را بشناسد.

اگر PostgreSQL را محلی نصب کرده‌اید و `psql` در PATH است:

```bash
psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 5432 -U educourse -d educourse -f backups/phase1.sql
python manage.py migrate
```

نام کاربر و دیتابیس، میزبان و پورت را مطابق `.env` خود تغییر دهید؛ `psql` فایل `.env` پروژه را خودکار نمی‌خواند و در صورت نیاز رمز را تعاملی می‌پرسد. روی دیتابیس دارای جدول بازیابی را اجرا نکنید؛ برای این مسیر، قبل از بازیابی `migrate` نزنید و فقط پس از موفقیت بازیابی آن را اجرا کنید.

توقف دیتابیس بدون پاک شدن داده‌ها:

```bash
docker compose stop db
```
