# گزارش فاز دوم: سامانه مدیریت دوره‌های آموزشی

## ۱. محدوده فاز دوم

طبق بخش ۲.۲ فایل توضیحات پروژه، در این فاز موارد زیر انجام شده است:

- تعریف viewها، URLها و templateها
- تعریف فرم‌های موردنیاز
- ورود داده آزمایشی

با این فاز، همه امکانات اصلی مدرس و دانشجو در بخش ۳.۸ از طریق صفحه‌های سایت قابل استفاده هستند و دیگر برای کار عادی به پنل مدیر نیازی نیست. مدل‌های `Category`، `Course`، `Lesson` و `Enrollment` همان طراحی فاز اول را دارند و فقط چند متد کمکی ساده (مثل `remaining_capacity` و `is_full`) به آن‌ها اضافه شده است. تنها تغییر ساختاری، جایگزینی مدل `Profile` با مدل کاربر اختصاصی بر پایه `AbstractUser` به درخواست استاد است؛ به همین دلیل migrationهای اولیه از نو ساخته شده‌اند (بخش ۸).

| امکان خواسته‌شده | صفحه |
| --- | --- |
| ثبت‌نام و ورود مدرس و دانشجو | `/accounts/signup/` و `/accounts/login/` |
| تعریف دوره (عنوان، توضیحات، ظرفیت، زمان، هزینه) | `/courses/new/` و ویرایش در `/courses/<id>/edit/` |
| تعریف جلسات دوره | `/courses/<id>/lessons/new/` |
| مشاهده دانشجویان ثبت‌نام‌شده | `/enrollments/course/<id>/students/` |
| ثبت نمره یا ارزیابی دانشجو | `/enrollments/<id>/grade/` |
| مشاهده همه دوره‌ها | `/courses/` |
| جستجو بر اساس عنوان و موضوع | `/courses/?q=...&category=...` |
| مشاهده جزئیات دوره | `/courses/<id>/` |
| ثبت‌نام در دوره | دکمه ثبت‌نام در صفحه جزئیات (POST به `/enrollments/enroll/<id>/`) |
| مشاهده دوره‌های ثبت‌نام‌شده | `/enrollments/my/` |
| محدود کردن ظرفیت دوره (امتیازی) | بررسی ظرفیت هنگام ثبت‌نام |

## ۲. URLها

فایل `educourse/urls.py` آدرس صفحه اصلی را مستقیماً تعریف می‌کند و آدرس‌های هر اپ را با `include` به فایل `urls.py` همان اپ می‌سپارد. هر اپ `app_name` دارد تا نام آدرس‌ها تکراری نشوند؛ مثلاً در template از `{% url 'courses:detail' course.pk %}` استفاده شده است.

| آدرس | نام | View | دسترسی |
| --- | --- | --- | --- |
| `/` | `home` | `courses.views.home` | همه |
| `/accounts/signup/` | `accounts:signup` | `accounts.views.signup` | کاربر واردنشده |
| `/accounts/login/` | `accounts:login` | `LoginView` آماده Django | همه |
| `/accounts/logout/` | `accounts:logout` | `LogoutView` آماده Django (فقط POST) | کاربر واردشده |
| `/courses/` | `courses:list` | `CourseListView` | همه |
| `/courses/<pk>/` | `courses:detail` | `CourseDetailView` | همه |
| `/courses/teaching/` | `courses:teaching` | `teaching_courses` | مدرس |
| `/courses/new/` | `courses:create` | `course_create` | مدرس |
| `/courses/<pk>/edit/` | `courses:update` | `course_update` | مدرس همان دوره |
| `/courses/<course_id>/lessons/new/` | `courses:lesson_create` | `lesson_create` | مدرس همان دوره |
| `/courses/lessons/<pk>/edit/` | `courses:lesson_update` | `lesson_update` | مدرس همان دوره |
| `/courses/lessons/<pk>/delete/` | `courses:lesson_delete` | `lesson_delete` | مدرس همان دوره |
| `/enrollments/enroll/<course_id>/` | `enrollments:enroll` | `enroll` (فقط POST) | دانشجو |
| `/enrollments/my/` | `enrollments:my` | `my_enrollments` | دانشجو |
| `/enrollments/course/<course_id>/students/` | `enrollments:course_students` | `course_students` | مدرس همان دوره |
| `/enrollments/<pk>/grade/` | `enrollments:grade` | `grade_enrollment` | مدرس همان دوره |
| `/admin/` | — | پنل مدیر Django | مدیر سایت |

## ۳. معرفی Viewها

بیشتر viewها **تابعی (Function-Based)** هستند، چون روند آن‌ها ساده و قابل دنبال کردن است: اگر درخواست GET باشد فرم خالی نمایش داده می‌شود و اگر POST باشد فرم با داده‌ها ساخته (bound) و با `is_valid()` بررسی می‌شود. برای فهرست و جزئیات دوره از **viewهای کلاسی آماده (Generic Class-Based)** یعنی `ListView` و `DetailView` استفاده شده است. ورود و خروج هم با `LoginView` و `LogoutView` آماده Django انجام می‌شود که با `as_view()` و پارامتر `template_name` تنظیم شده‌اند.

### اپ accounts

- **`signup`**: فرم `SignUpForm` را نمایش می‌دهد. پس از ارسال معتبر، کاربر را با نقش و شماره تماس در یک ذخیره می‌سازد (این فیلدها روی خود مدل `User` هستند؛ بخش ۸). سپس کاربر را با `login()` وارد می‌کند.
- **`LoginView`**: فرم ورود آماده Django. اگر کاربر از صفحه‌ای محافظت‌شده به ورود هدایت شده باشد، پس از ورود به همان صفحه (`next`) برمی‌گردد.
- **`LogoutView`**: خروج؛ در Django 5 فقط با POST انجام می‌شود، بنابراین دکمه خروج در منو داخل یک فرم کوچک با `csrf_token` است.

### اپ courses

- **`home`**: صفحه اصلی با شش دوره جدید، فهرست موضوع‌ها و کادر جستجو.
- **`CourseListView`** (`ListView`): فهرست همه دوره‌ها. در `get_queryset()` فرم جستجو با داده‌های GET ساخته می‌شود؛ عبارت جستجو با `Q` در عنوان دوره **یا** نام موضوع جستجو می‌شود و در صورت انتخاب موضوع، فیلتر موضوع هم اعمال می‌شود. در `get_context_data()` فرم جستجو به template فرستاده می‌شود.
- **`CourseDetailView`** (`DetailView`): جزئیات دوره و جلسه‌ها. در `get_context_data()` ظرفیت باقی‌مانده، مالک بودن کاربر و ثبت‌نام قبلی دانشجو محاسبه می‌شود تا template دکمه مناسب را نشان دهد.
- **`teaching_courses`**: دوره‌هایی که مدرس واردشده تدریس می‌کند، با تعداد ثبت‌نام هر دوره.
- **`course_create`**: تعریف دوره. اگر موضوعی وجود نداشته باشد پیام خطا نمایش داده می‌شود (مطابق نمودار فرایند ۳.۱). فرم با `commit=False` ذخیره می‌شود تا مدرس دوره از کاربر واردشده تعیین شود و از فرم گرفته نشود.
- **`course_update`**: ویرایش دوره، فقط توسط مدرس همان دوره.
- **`lesson_create` / `lesson_update`**: افزودن و ویرایش جلسه. شماره جلسه بعدی به صورت پیش‌فرض پیشنهاد می‌شود.
- **`lesson_delete`**: با GET صفحه تأیید و با POST حذف جلسه؛ چون حذف، اطلاعات را تغییر می‌دهد نباید با GET انجام شود.

### اپ enrollments

- **`enroll`**: ثبت‌نام دانشجو در دوره. با `@require_POST` فقط درخواست POST را می‌پذیرد. ثبت‌نام تکراری و تکمیل ظرفیت بررسی می‌شوند و نتیجه با پیام (messages) نمایش داده می‌شود. بررسی ظرفیت و ساخت ثبت‌نام داخل یک تراکنش و با `select_for_update()` روی دوره انجام می‌شود تا دو درخواست هم‌زمان نتوانند از ظرفیت عبور کنند؛ این همان نکته‌ای است که در گزارش فاز اول برای پیاده‌سازی بعدی ذکر شده بود.
- **`my_enrollments`**: دوره‌های ثبت‌نامی دانشجو به همراه نمره و ارزیابی.
- **`course_students`**: فهرست دانشجویان یک دوره برای مدرس همان دوره.
- **`grade_enrollment`**: ثبت یا ویرایش نمره و ارزیابی یک دانشجو با `GradeForm`.

### کنترل دسترسی

- viewهایی که کاربر واردشده لازم دارند با `@login_required` مشخص شده‌اند؛ کاربر واردنشده به صفحه ورود هدایت می‌شود.
- تابع‌های `get_instructor` و `get_student` در `accounts/utils.py` نقش کاربر را بررسی می‌کنند و در صورت نداشتن نقش مناسب، `PermissionDenied` (خطای 403) برمی‌گردانند.
- تابع `get_own_course` در `courses/views.py` علاوه بر نقش، بررسی می‌کند که دوره متعلق به همین مدرس باشد.
- اگر دوره، جلسه یا ثبت‌نام وجود نداشته باشد، `get_object_or_404` خطای 404 برمی‌گرداند.

استفاده از سیستم Permission جنگو و داشبورد اختصاصی، طبق فایل پروژه جزو بخش‌های امتیازی فاز چهارم است.

## ۴. فرم‌ها

| فرم | نوع | کاربرد |
| --- | --- | --- |
| `SignUpForm` | `UserCreationForm` + فیلدهای اضافه | نام کاربری، نام، نام خانوادگی، ایمیل، رمز، نقش و شماره تماس؛ همه فیلدهای مدل `User` هستند و انتخاب نقش اجباری است |
| `AuthenticationForm` | فرم آماده Django | فرم ورود که `LoginView` استفاده می‌کند |
| `CourseSearchForm` | `forms.Form` | جستجو با متد GET؛ فیلد متن و انتخاب موضوع (`ModelChoiceField`) |
| `CourseForm` | `ModelForm` روی `Course` | تعریف و ویرایش دوره؛ فیلد مدرس در فرم نیست |
| `LessonForm` | `ModelForm` روی `Lesson` | تعریف و ویرایش جلسه |
| `GradeForm` | `ModelForm` روی `Enrollment` | ثبت نمره و ارزیابی |

نکات اعتبارسنجی:

- `ModelForm` اعتبارسنجی‌های مدل را هم اجرا می‌کند؛ بنابراین ظرفیت حداقل یک، هزینه نامنفی، نمره بین ۰ تا ۲۰ و شرط «پایان بعد از شروع» (متد `clean` مدل) در فرم‌ها خطای مناسب نشان می‌دهند.
- فیلد `course` در `LessonForm` نیست، پس Django یکتایی «دوره + شماره جلسه» را خودش بررسی نمی‌کند. به همین دلیل متد `clean_number` در فرم این یکتایی را بررسی می‌کند.
- فیلدهای زمان با ویجت `datetime-local` مرورگر نمایش داده می‌شوند.
- همه فرم‌های POST دارای `{% csrf_token %}` هستند.
- نمره خالی با نمره صفر فرق دارد؛ در templateها از فیلتر `default_if_none` استفاده شده تا نمره صفر «ثبت نشده» نمایش داده نشود.

## ۵. Templateها

- پوشه `templates` اصلی پروژه در `TEMPLATES['DIRS']` تنظیم شده و templateهای هر اپ در پوشه `templates/<نام اپ>/` همان اپ قرار دارند.
- **وراثت**: همه صفحه‌ها با `{% extends "base.html" %}` از قالب پایه ارث می‌برند و بلوک‌های `title` و `content` را پر می‌کنند. منوی بالا، پیام‌ها و پانویس فقط در `base.html` نوشته شده‌اند. منو بر اساس نقش کاربر (مدرس، دانشجو، مدیر یا کاربر واردنشده) لینک‌های متفاوت نشان می‌دهد.
- **include**: بخش‌های تکراری در `templates/includes/` هستند: `course_card.html` (کارت دوره)، `form_fields.html` (نمایش فیلدهای فرم با خطاها) و `messages.html` (پیام‌ها).
- **تگ‌ها و فیلترهای استفاده‌شده**: `if/elif/else`، `for` با `empty`، `url`، `csrf_token`، `load static`، و فیلترهای `date`، `truncatewords`، `default`، `default_if_none`، `length` و `linebreaksbr`.
- **فیلتر سفارشی**: `price_display` در `courses/templatetags/course_extras.py` هزینه صفر را «رایگان» و بقیه را مثلاً «2,500,000 تومان» نمایش می‌دهد و با `{% load course_extras %}` استفاده می‌شود.
- **صفحه‌های خطا**: `404.html` و `403.html` در بالاترین سطح پوشه templates هستند. صفحه 403 همیشه نمایش داده می‌شود؛ صفحه 404 اختصاصی فقط وقتی `DEBUG=False` است دیده می‌شود.
- **فایل‌های static**: `static/css/style.css` (استایل ساده راست‌به‌چپ) و `static/img/logo.svg`؛ مسیر آن‌ها در `STATICFILES_DIRS` تنظیم شده است.

فهرست templateها:

| فایل | View |
| --- | --- |
| `templates/base.html` | قالب پایه همه صفحه‌ها |
| `accounts/signup.html`، `accounts/login.html` | ثبت‌نام و ورود |
| `courses/home.html` | صفحه اصلی |
| `courses/course_list.html`، `courses/course_detail.html` | فهرست و جزئیات دوره |
| `courses/teaching_courses.html` | دوره‌های مدرس |
| `courses/course_form.html` | تعریف و ویرایش دوره |
| `courses/lesson_form.html`، `courses/lesson_confirm_delete.html` | جلسه‌ها |
| `enrollments/my_enrollments.html` | دوره‌های دانشجو |
| `enrollments/course_students.html`، `enrollments/grade_form.html` | دانشجویان دوره و ثبت نمره |

## ۶. داده آزمایشی

دستور `python manage.py seed_data` (فایل `courses/management/commands/seed_data.py`) داده‌های زیر را وارد می‌کند. اگر داده‌ها قبلاً وارد شده باشند، دستور کاری انجام نمی‌دهد.

| داده | مقدار |
| --- | --- |
| موضوع | برنامه‌نویسی، پایگاه داده، طراحی وب |
| مدرس | `teacher1`، `teacher2` |
| دانشجو | `student1`، `student2`، `student3` |
| دوره | ۴ دوره با زمان شروع از یک هفته بعد؛ یکی رایگان و یکی با ظرفیت ۲ نفر |
| جلسه | ۳ جلسه برای هر دوره |
| ثبت‌نام | ۵ ثبت‌نام؛ دو مورد نمره دارند و دوره «HTML و CSS مقدماتی» پر است |

رمز همه کاربرهای آزمایشی `educourse1234` است. این حساب‌ها فقط برای اجرای محلی و تحویل پروژه هستند.

بکاپ دیتابیس این فاز در `backups/phase2.sql` است و شامل جدول‌ها، داده‌های آزمایشی بالا و اطلاعات داخلی Django است. حساب مدیر سایت، sessionها و تاریخچه پنل مدیر از این بکاپ حذف شده‌اند.

پروژه هم بدون Docker (Python و PostgreSQL نصب‌شده) و هم با Docker اجرا می‌شود: `compose.yaml` یک سرویس `db` (PostgreSQL 16) و یک سرویس `web` (جنگو، ساخته‌شده از `Dockerfile`) دارد. مراحل هر روش در README آمده است.

## ۷. بررسی انجام‌شده

- `python manage.py check` و `python manage.py makemigrations --check` بدون خطا اجرا شدند.
- همه مسیرها با کلاینت تست Django روی PostgreSQL بررسی شدند (داخل تراکنشی که در پایان برگردانده شد): ثبت‌نام و ورود، جستجو و فیلتر، ثبت‌نام در دوره، جلوگیری از ثبت‌نام تکراری و بیش از ظرفیت، رد درخواست GET برای ثبت‌نام، خطای 403 برای نقش یا مالک نادرست، خطای 404، تعریف و ویرایش دوره، خطای تاریخ نامعتبر، افزودن، ویرایش و حذف جلسه، خطای شماره جلسه تکراری، ثبت نمره معتبر، نمره بیشتر از ۲۰، نمره صفر و نمره خالی.
- صفحه‌ها در مرورگر باز و بررسی شدند.

تست‌های خودکار پروژه طبق فایل درس در فاز چهارم نوشته می‌شوند. Manager سفارشی، مدیریت session و cookie و log مربوط به فاز سوم هستند.

## ۸. تغییر مدل کاربر به AbstractUser

به درخواست استاد، مدل `Profile` حذف شد و مدل کاربر اختصاصی پروژه با ارث‌بری از `AbstractUser` ساخته شد.

### چه چیزی تغییر کرد

| پیش از تغییر | پس از تغییر |
| --- | --- |
| `User` آماده Django + مدل `Profile` با `OneToOneField` | مدل `accounts.User(AbstractUser)` |
| نقش، شماره تماس و توضیحات در جدول `accounts_profile` | فیلدهای `role`، `phone` و `bio` روی خود کاربر، در جدول `accounts_user` |
| `Course.instructor` و `Enrollment.student` به `Profile` اشاره می‌کردند | هر دو با `settings.AUTH_USER_MODEL` به `User` اشاره می‌کنند |
| `request.user.profile.is_instructor` | `request.user.is_instructor` |
| مدیر سایت پروفایل نداشت | نقش مدیر سایت خالی است (`role` با `blank=True`) |

- در `settings.py`: `AUTH_USER_MODEL = "accounts.User"`.
- `limit_choices_to={"role": "instructor"}` و `{"role": "student"}` مثل قبل روی دو ForeignKey باقی مانده‌اند.
- `SignUpForm` از `UserCreationForm` ارث می‌برد و `Meta.model` آن مدل جدید است؛ فیلدهای `role` و `phone` مستقیماً از مدل می‌آیند. چون `role` در مدل می‌تواند خالی باشد، در فرم ثبت‌نام اجباری شده است. دیگر به `transaction.atomic()` نیاز نیست، چون فقط یک رکورد ذخیره می‌شود.
- در پنل مدیریت، کلاس `CustomUserAdmin` از `UserAdmin` آماده Django ارث می‌برد و بخش «اطلاعات آموزشی» (نقش، تماس، توضیحات) را به فرم‌های ساخت و ویرایش کاربر اضافه می‌کند.
- در کدها و دستور `seed_data` به‌جای import مستقیم مدل، از `get_user_model()` و `settings.AUTH_USER_MODEL` استفاده شده است.
- در templateها `course.instructor.user.username` به `course.instructor.username` تبدیل شد و join اضافه با جدول پروفایل حذف شد.

### چرا AbstractUser

- مستندات Django توصیه می‌کند در هر پروژه جدید از ابتدا مدل کاربر اختصاصی تعریف شود، چون تغییر آن بعد از اولین migration دشوار است.
- اطلاعات کاربر در یک جدول است؛ برای دانستن نقش نیازی به join و نگرانی از «کاربر بدون پروفایل» نیست.
- در آینده می‌توان بدون تغییر ساختار جدول‌ها فیلد جدیدی به کاربر اضافه کرد.
- `AbstractUser` (و نه `AbstractBaseUser`) انتخاب شد، چون فیلدهای آماده نام کاربری، نام، ایمیل و مجوزها لازم بودند و فقط چند فیلد اضافه می‌شد.

### Migration و دیتابیس

تغییر `AUTH_USER_MODEL` روی دیتابیسی که قبلاً migrate شده پشتیبانی نمی‌شود؛ بنابراین migrationهای `0001_initial` هر سه اپ از نو ساخته شدند و دیتابیس باید خالی ساخته شود (روش در README). داده‌های واقعی‌ای وجود نداشت و داده آزمایشی با `seed_data` دوباره ساخته می‌شود. بکاپ `backups/phase2.sql` با ساختار جدید دوباره گرفته شد؛ `backups/phase1.sql` فقط به‌عنوان تحویلی فاز اول نگه داشته شده و با migrationهای جدید سازگار نیست.

### بررسی پس از تغییر

`check`، `makemigrations --check`، `migrate` روی دیتابیس خالی PostgreSQL 16 و `seed_data` بدون خطا اجرا شدند. همه مسیرهای بخش ۷ دوباره با کلاینت تست Django بررسی شدند (۳۹ مورد، از جمله ثبت‌نام بدون نقش، نقش خالی superuser، صفحه‌های کاربر در پنل مدیریت و محدود شدن فهرست مدرس به نقش مدرس). بازیابی `phase2.sql` در دیتابیس خالی و اجرای همان بررسی‌ها روی آن نیز موفق بود.

