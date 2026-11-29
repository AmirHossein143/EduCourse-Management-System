# سامانه مدیریت دوره‌های آموزشی — فاز سوم

پروژه درس برنامه‌نویسی وب، موضوع «مدیریت دوره‌های آموزشی» (بند ۳.۸ فایل پروژه).

- **فاز اول:** تعریف اپ‌ها، فرایندها و مدل‌ها.
- **فاز دوم:** viewها، URLها، templateها، فرم‌ها و داده آزمایشی. مدرس و دانشجو از طریق صفحه‌های سایت ثبت‌نام و وارد می‌شوند؛ مدرس دوره و جلسه تعریف می‌کند و نمره ثبت می‌کند؛ دانشجو دوره‌ها را جستجو می‌کند و در آن‌ها ثبت‌نام می‌کند.
- **فاز سوم:** Managerهای سفارشی، نمایش دوره‌های اخیراً دیده‌شده در صفحه اصلی، نمایش زمان بازدید قبلی در فهرست دوره‌ها و ثبت رویدادها در ترمینال و فایل `logs/educourse.log`.

## فایل‌های مهم فاز سوم

- [گزارش فاز سوم](docs/phase3.md) کاربرد Managerها، session و cookie و روش بررسی log را توضیح می‌دهد.
- [بکاپ PostgreSQL فاز سوم با داده آزمایشی](backups/phase3.sql) را می‌توان با روش بازیابی فاز دوم و با جایگزینی نام فایل، در یک دیتابیس خالی بازیابی کرد.

برای اجرای فاز سوم روی دیتابیس فاز دوم، `python manage.py migrate` را اجرا کنید. در روش اجرای کامل با Docker این مرحله هنگام شروع سرویس `web` انجام می‌شود.

## فایل‌های مهم فاز دوم

- [گزارش فاز دوم: URLها، viewها، فرم‌ها، templateها و داده آزمایشی](docs/phase2.md)
- viewها: [accounts](accounts/views.py)، [courses](courses/views.py)، [enrollments](enrollments/views.py)
- فرم‌ها: [accounts](accounts/forms.py)، [courses](courses/forms.py)، [enrollments](enrollments/forms.py)
- [قالب پایه سایت](templates/base.html)
- [دستور ورود داده آزمایشی](courses/management/commands/seed_data.py)
- [بکاپ PostgreSQL فاز دوم با داده آزمایشی](backups/phase2.sql)

## تغییر مدل کاربر به AbstractUser

به درخواست استاد، مدل `Profile` حذف شد و پروژه از مدل کاربر اختصاصی `accounts.User` استفاده می‌کند که از `AbstractUser` ارث می‌برد و در `settings.py` با `AUTH_USER_MODEL = "accounts.User"` معرفی شده است. نقش، شماره تماس و توضیحات حالا فیلدهای خود کاربر هستند. جزئیات در [بخش ۸ گزارش فاز دوم](docs/phase2.md#۸-تغییر-مدل-کاربر-به-abstractuser) آمده است.

**اگر پروژه را قبل از این تغییر اجرا کرده‌اید:** migrationها از نو ساخته شده‌اند و روی دیتابیس قدیمی اجرا نمی‌شوند. دیتابیس را طبق بخش [شروع دوباره با دیتابیس خالی](#شروع-دوباره-با-دیتابیس-خالی) پاک کنید و دوباره بسازید.

## فایل‌های مهم فاز اول

- [نمودارهای فرآیند به‌صورت تصویری و قابل چاپ](docs/process-diagrams/process-diagrams.html)؛ برای نسخه PDF، این صفحه را در مرورگر باز کنید و با Print → Save as PDF ذخیره کنید (کاغذ A3 در خود صفحه تنظیم شده است).
- [گزارش فاز اول و نمودار فرایندها](docs/phase1.md)؛ نمودارهای Mermaid را در GitHub یا Markdown Preview نسخه‌های جدید VS Code ببینید. در ویرایشگر متنی فقط کد نمودارها دیده می‌شود.
- [مدل کاربر (AbstractUser)](accounts/models.py)
- [مدل موضوع، دوره و جلسه](courses/models.py)
- [مدل ثبت‌نام و نمره](enrollments/models.py)
- [بکاپ PostgreSQL فاز اول](backups/phase1.sql)

## راه‌اندازی

پروژه را به سه روش می‌توان اجرا کرد. هر سه از یک فایل `.env` استفاده می‌کنند؛ فقط یکی را انتخاب کنید:

| روش | لازم است | مناسب برای |
| --- | --- | --- |
| [الف: بدون Docker](#روش-الف-بدون-docker) | Python و PostgreSQL نصب‌شده | اجرای عادی روی سیستم |
| [ب: همه پروژه با Docker](#روش-ب-همه-پروژه-با-docker) | فقط Docker Desktop | وقتی Python یا PostgreSQL نصب نیست |
| [ج: فقط دیتابیس با Docker](#روش-ج-فقط-دیتابیس-با-docker) | Python و Docker Desktop | وقتی PostgreSQL نصب نیست ولی می‌خواهید جنگو روی سیستم اجرا شود |

نسخه‌ها: Python 3.10 تا 3.14 (آزموده با 3.12 و 3.14)، Django 5.2.18 و PostgreSQL 16 یا جدیدتر. در این پروژه از SQLite استفاده نمی‌شود.

### گام مشترک: فایل `.env`

دستورها را در پوشه‌ای اجرا کنید که `manage.py` در آن است. از فایل `.env.example` یک کپی با نام `.env` بسازید. در PowerShell:

```powershell
Copy-Item .env.example .env
```

در لینوکس و مک:

```bash
cp .env.example .env
```

داخل `.env`، مقدار `DB_PASSWORD` را رمز دیتابیس و `DJANGO_SECRET_KEY` را یک رشته تصادفی بگذارید. برای ساخت رشته تصادفی:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

این فایل محلی است و وارد گیت نمی‌شود؛ روی هر سیستم جدید باید دوباره ساخته شود. برای اجرای محلی، `DJANGO_DEBUG=True` را نگه دارید تا فایل‌های static (CSS سایت و پنل مدیریت) سرو شوند.

### روش الف: بدون Docker

**۱. ساخت کاربر و دیتابیس در PostgreSQL.** در pgAdmin یا `psql` با حساب مدیر (`postgres`) یک کاربر و یک دیتابیس متعلق به آن بسازید. در ویندوز، اگر `psql` در PATH نیست، آن را از پوشه نصب اجرا کنید (عدد نسخه را مطابق نسخه نصب‌شده تغییر دهید):

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres
```

سپس داخل `psql`:

```sql
CREATE USER educourse;
\password educourse
CREATE DATABASE educourse OWNER educourse;
\q
```

دستور `\password` رمز را تعاملی می‌گیرد؛ همان رمز را در `DB_PASSWORD` فایل `.env` بنویسید. در `.env` مقدار `DB_PORT=5432` بماند.

**۲. محیط مجازی و نصب وابستگی‌ها:**

```bash
python -m venv .venv
```

فعال کردن محیط در PowerShell ویندوز:

```powershell
.venv\Scripts\Activate.ps1
```

در لینوکس و مک:

```bash
source .venv/bin/activate
```

اگر PowerShell اجرای `Activate.ps1` را مسدود کرد، محیط را فعال نکنید و در دستورهای بعدی به‌جای `python` بنویسید `.venv\Scripts\python`.

```bash
python -m pip install -r requirements.txt
```

**۳. ساخت جدول‌ها، داده آزمایشی و اجرا:**

```bash
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

سایت روی `http://127.0.0.1:8000/` در دسترس است. ادامه در بخش [پس از اجرا](#پس-از-اجرا).

### روش ب: همه پروژه با Docker

Docker Desktop را اجرا کنید و منتظر بمانید تا کاملاً بالا بیاید. Python و PostgreSQL روی سیستم لازم نیستند. در `.env` فقط `DB_PASSWORD` و `DJANGO_SECRET_KEY` مهم هستند؛ `DB_HOST` و `DB_PORT` در این روش نادیده گرفته می‌شوند.

```bash
docker compose up --build
```

این دستور دو کانتینر می‌سازد: `db` (PostgreSQL 16) و `web` (جنگو). کانتینر `web` هر بار هنگام شروع، `migrate` را اجرا می‌کند و سپس سرور را روی `http://127.0.0.1:8000/` بالا می‌آورد. کد پروژه به کانتینر وصل است، پس تغییر فایل‌ها بدون build دوباره دیده می‌شود. اولین اجرا برای دریافت ایمیج‌ها به اینترنت نیاز دارد.

در یک ترمینال دیگر، داده آزمایشی را وارد کنید:

```bash
docker compose exec web python manage.py seed_data
```

بقیه دستورهای `manage.py` هم به همین شکل اجرا می‌شوند، مثلاً `docker compose exec web python manage.py createsuperuser`.

توقف بدون پاک شدن داده‌ها:

```bash
docker compose down
```

### روش ج: فقط دیتابیس با Docker

Docker Desktop را اجرا کنید. دیتابیس Docker روی پورت **5433** سیستم در دسترس است تا با PostgreSQL نصب‌شده (پورت 5432) تداخل نداشته باشد؛ پس در `.env` بنویسید:

```text
DB_PORT=5433
```

سپس:

```bash
docker compose up -d --wait db
```

این دستور کاربر و دیتابیس را با مقادیر `.env` می‌سازد و منتظر آماده شدن PostgreSQL می‌ماند. بعد مراحل ۲ و ۳ [روش الف](#روش-الف-بدون-docker) را انجام دهید. توقف دیتابیس: `docker compose stop db`.

> رمز دیتابیس Docker فقط در اولین اجرا از `.env` خوانده می‌شود. اگر بعداً `DB_PASSWORD` را تغییر دهید، دیتابیس Docker را طبق بخش بعد از نو بسازید.

### شروع دوباره با دیتابیس خالی

اگر دیتابیس از نسخه قبل از `AbstractUser` مانده یا می‌خواهید از صفر شروع کنید (همه داده‌ها پاک می‌شوند):

**با Docker (روش ب و ج):** گزینه `-v` volume داده دیتابیس را هم پاک می‌کند.

```bash
docker compose down -v
```

سپس دوباره `docker compose up --build` (روش ب) یا `docker compose up -d --wait db` (روش ج) را اجرا کنید.

**بدون Docker (روش الف):** در `psql` با حساب `postgres`:

```sql
DROP DATABASE educourse;
CREATE DATABASE educourse OWNER educourse;
```

سپس `python manage.py migrate` و `python manage.py seed_data` را اجرا کنید. اگر سرور جنگو یا pgAdmin به دیتابیس وصل است، ابتدا آن‌ها را ببندید.

### پس از اجرا

دستور `seed_data` داده‌های آزمایشی را وارد می‌کند: سه موضوع، دو مدرس (`teacher1` و `teacher2`)، سه دانشجو (`student1` تا `student3`)، چهار دوره با جلسه‌ها و چند ثبت‌نام. رمز همه این کاربرها `educourse1234` است. اجرای دوباره دستور، داده تکراری نمی‌سازد.

صفحه اصلی را باز کنید و با یکی از حساب‌های آزمایشی وارد شوید، یا از صفحه «ثبت‌نام» یک حساب مدرس یا دانشجو بسازید. نقش کاربر (مدرس یا دانشجو) در فرم ثبت‌نام سایت انتخاب می‌شود و انتخاب آن اجباری است.

| کاربر | کارهایی که می‌توان امتحان کرد |
| --- | --- |
| `teacher1` | «دوره‌های من»، تعریف و ویرایش دوره، افزودن جلسه، دیدن دانشجوها و ثبت نمره |
| `student1` | جستجوی دوره، ثبت‌نام در دوره، «دوره‌های ثبت‌نامی من» و دیدن نمره؛ دوره «HTML و CSS مقدماتی» پر است |

برای پنل مدیریت (`/admin/`) و افزودن موضوع جدید، یک حساب superuser بسازید (در روش ب با پیشوند `docker compose exec web`):

```bash
python manage.py createsuperuser
```

نقش مدرس یا دانشجو با مجوز ادمین فرق دارد. نقش حساب superuser خالی است؛ در سایت فقط صفحه‌های عمومی و لینک پنل مدیریت را می‌بیند. موضوع‌ها فقط از پنل مدیریت اضافه می‌شوند.

## بررسی مدل‌ها

```bash
python manage.py check --database default
python manage.py makemigrations --check --dry-run
python manage.py showmigrations
```

اعتبارسنجی مقدارها در فرم‌های سایت و ادمین انجام می‌شود. اگر در shell داده می‌سازید، قبل از `save()`، متد `full_clean()` را صدا بزنید؛ خود `save()` آن را اجرا نمی‌کند. یکتایی ثبت‌نام و شماره جلسه علاوه بر اعتبارسنجی، در دیتابیس هم اعمال می‌شود.

## بکاپ دیتابیس

### بکاپ فاز دوم

فایل `backups/phase2.sql` بکاپ دیتابیس فاز دوم است و جدول‌ها، داده‌های آزمایشی `seed_data` و اطلاعات داخلی Django را دارد. حساب مدیر سایت، sessionها و تاریخچه پنل مدیر در آن نیست. این فایل پس از تغییر به `AbstractUser` با PostgreSQL 16 ساخته شده و بازیابی آن روی PostgreSQL 16 و 18 آزموده شده است. کلاینت `psql` باید دست‌کم نسخه 16.10 باشد تا دستور `\restrict` را بشناسد.

بکاپ را فقط در یک دیتابیس **خالی** بازیابی کنید و پیش از آن `migrate` نزنید. راه ساده‌تر برای رسیدن به همین داده‌ها، اجرای `migrate` و سپس `seed_data` است.

بدون Docker (اگر `psql` در PATH نیست، مسیر کامل آن را مثل روش الف بنویسید):

```bash
psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 5432 -U educourse -d educourse -f backups/phase2.sql
python manage.py migrate
```

با Docker، ابتدا فقط دیتابیس را بالا بیاورید، چون کانتینر `web` هنگام شروع خودش `migrate` می‌زند:

```bash
docker compose up -d --wait db
docker compose cp backups/phase2.sql db:/tmp/phase2.sql
docker compose exec -T db sh -c 'psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /tmp/phase2.sql'
docker compose up --build
```

این دستورها در PowerShell نیز کار می‌کنند و به ورودی `<` نیاز ندارند. فایل‌های `.sql` شامل دستورهای مخصوص `psql` مانند `\restrict` و داده‌های `COPY ... FROM stdin` هستند؛ آن‌ها را با Query Tool در pgAdmin اجرا نکنید. `psql` فایل `.env` پروژه را خودکار نمی‌خواند و در صورت نیاز رمز را تعاملی می‌پرسد.

### ساخت بکاپ از دیتابیس خودتان

با Docker، فایل را داخل کانتینر بسازید و سپس کپی کنید:

```bash
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f /tmp/educourse.dump'
docker compose cp db:/tmp/educourse.dump backups/educourse.dump
```

بدون Docker:

```bash
pg_dump -h 127.0.0.1 -p 5432 -U educourse -d educourse -Fc -f backups/educourse.dump
```

در Windows PowerShell 5.1 و PowerShell قدیمی‌تر از 7.4، هدایت خروجی باینری با `>` می‌تواند بکاپ `-Fc` را خراب کند؛ به همین دلیل در دستورهای بالا از `-f` استفاده شده است. این بکاپ ممکن است شامل حساب‌ها و داده‌های شخصی باشد، پس فایل‌های `backups/*.dump` از گیت کنار گذاشته شده‌اند.

### بکاپ فاز اول

> **توجه:** این بکاپ ساختار فاز اول (جدول `auth_user` و مدل `Profile`) را دارد و با migrationهای فعلی سازگار نیست؛ فقط به‌عنوان تحویلی فاز اول نگه داشته شده است. اگر آن را بازیابی کنید، `migrate` بعدی خطا می‌دهد. برای اجرای پروژه از `migrate` و `seed_data` یا بکاپ فاز دوم استفاده کنید.

فایل `backups/phase1.sql` بکاپ دیتابیس فاز اول است؛ جدول‌های پروژه و اطلاعات داخلی migrationها و مجوزهای Django را دارد، ولی کاربر، رمز یا داده شخصی ندارد.
