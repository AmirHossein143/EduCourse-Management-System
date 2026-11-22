"""Build the standalone Persian process report. No application/database changes."""
from pathlib import Path
from html import escape
import argparse

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TMP = ROOT / 'tmp' / 'process-diagrams'
W, H = 1190, 1600


class Diagram:
    def __init__(self, role):
        self.nodes = {}
        self.shapes = []
        self.edges = []
        self.background = f'''<rect x="24" y="20" width="802" height="1540" rx="16" fill="#f3f7fb"/>
        <rect x="838" y="20" width="328" height="1540" rx="16" fill="#eef9f7"/>
        <text x="425" y="60" class="lane">سامانه | بررسی و واکنش</text>
        <text x="1002" y="60" class="lane">{role} | اقدام کاربر</text>'''

    def node(self, key, x, y, text, kind='action', user=False, width=None):
        lines = text.split('|')
        width = width or (264 if user else 300)
        height = (100 if len(lines) > 2 else 82) if kind == 'decision' else (78 if len(lines) > 2 else 58)
        if kind in ('start', 'end'):
            height = 46
        self.nodes[key] = (x, y, width, height)
        color = '#ffedb5' if kind == 'decision' else ('#d7eee9' if user else '#e1ebf6')
        stroke = '#b78418' if kind == 'decision' else ('#27786d' if user else '#4b7097')
        if kind == 'error': color, stroke = '#fff0ed', '#bf5a4a'
        if kind == 'end': color, stroke = '#e1efe5', '#47825b'
        if kind == 'start': color, stroke = '#253e5b', '#253e5b'
        if kind == 'decision':
            shape = f'<polygon points="{x},{y-height/2} {x+width/2},{y} {x},{y+height/2} {x-width/2},{y}"'
        elif kind in ('start', 'end'):
            shape = f'<ellipse cx="{x}" cy="{y}" rx="{width/2}" ry="{height/2}"'
        else:
            shape = f'<rect x="{x-width/2}" y="{y-height/2}" width="{width}" height="{height}" rx="9"'
        self.shapes.append(f'{shape} fill="{color}" stroke="{stroke}" stroke-width="1.7"/>')
        size = (16 if len(lines) > 2 else 17) if kind == 'decision' else 19
        fill = '#fff' if kind == 'start' else '#203650'
        for i, line in enumerate(lines):
            yy = y + (i-(len(lines)-1)/2)*23 + 6
            self.shapes.append(f'<text x="{x}" y="{yy}" font-size="{size}" fill="{fill}">{escape(line)}</text>')
        return key

    def port(self, key, side):
        x,y,w,h = self.nodes[key]
        return {'t':(x,y-h/2),'b':(x,y+h/2),'l':(x-w/2,y),'r':(x+w/2,y)}[side]

    def edge(self, a, b, label='', sides='bt', via=(), label_pos=None, error=False):
        points = [self.port(a,sides[0]), *via, self.port(b,sides[1])]
        # All routes are authored explicitly; avoid diagonal connectors.
        if len(points) == 2 and points[0][0] != points[1][0] and points[0][1] != points[1][1]:
            mid = (points[0][1] + points[1][1])/2
            points = [points[0], (points[0][0],mid), (points[-1][0],mid), points[-1]]
        coords = ' '.join(f'{x},{y}' for x,y in points)
        color = '#b45848' if error else '#506880'
        self.edges.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="1.8" marker-end="url(#arrow)"/>')
        if label:
            x,y = label_pos or ((points[0][0]+points[1][0])/2+20,(points[0][1]+points[1][1])/2)
            self.edges.append(f'<text x="{x}" y="{y}" class="edge-label">{escape(label)}</text>')

    def fail(self, decision, y, message, label='خیر'):
        key = decision+'_error'
        self.node(key,230,y,message,'error',width=250)
        self.node(key+'_end',55,y,'پایان','end',width=70)
        self.edge(decision,key,label,'lr',label_pos=(395,y-12),error=True)
        self.edge(key,key+'_end',sides='lr',error=True)

    def correction(self, decision, y, target, target_y, message):
        key = decision+'_fix'
        self.node(key,230,y,message,'error',width=250)
        self.edge(decision,key,'خیر','lr',label_pos=(395,y-12),error=True)
        self.edge(key,target,'اصلاح','rl',via=((405,y),(405,target_y)),label_pos=(445,target_y-12),error=True)

    def svg(self):
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
        <title>نمودار فرآیند با تفکیک مسئولیت کاربر و سامانه</title>
        <defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#506880"/></marker></defs>
        <style>text{{font-family:Tahoma,Arial,sans-serif;text-anchor:middle;direction:rtl;unicode-bidi:plaintext}} .lane{{font-size:23px;font-weight:bold;fill:#233f5b}} .edge-label{{font-size:16px;paint-order:stroke;stroke:#fff;stroke-width:6px;stroke-linejoin:round;fill:#344c65}}</style>
        {self.background}{''.join(self.edges)}{''.join(self.shapes)}</svg>'''


def planning():
    d=Diagram('مدرس')
    for args in [
        ('start',1000,115,'شروع','start',True,140),
        ('request',1000,195,'درخواست برنامه‌ریزی دوره','action',True),
        ('role',600,280,'کاربر پروفایل|مدرس دارد؟','decision'),
        ('topic',600,390,'موضوعی برای|انتخاب وجود دارد؟','decision'),
        ('input',1000,490,'انتخاب موضوع و ورود|اطلاعات دوره','action',True),
        ('valid',600,590,'اطلاعات دوره|معتبر است؟','decision'),
        ('save',600,695,'ذخیره دوره با|مدرس فعلی'),
        ('more',1000,800,'جلسه‌ای برای|افزودن دارد؟','decision',True),
        ('lesson',1000,910,'ورود عنوان، شماره|و زمان جلسه','action',True),
        ('lessonvalid',600,1015,'اطلاعات جلسه معتبر|و شماره آن یکتا است؟','decision'),
        ('savelesson',600,1120,'ذخیره جلسه در دوره'),
        ('result',600,1330,'نمایش دوره و|برنامه جلسه‌های ذخیره‌شده'),
        ('end',600,1430,'پایان موفق','end',False,210),
    ]: d.node(*args)
    d.edge('start','request'); d.edge('request','role')
    d.fail('role',280,'اعلام عدم دسترسی')
    d.edge('role','topic','بله'); d.fail('topic',390,'اعلام نبود موضوع')
    d.edge('topic','input','بله',label_pos=(625,450)); d.edge('input','valid')
    d.correction('valid',590,'input',490,'نمایش خطای اطلاعات دوره')
    d.edge('valid','save','بله'); d.fail('save',695,'اعلام خطای ذخیره دوره','خطا')
    d.edge('save','more','موفق',label_pos=(785,748)); d.edge('more','lesson','بله')
    d.edge('more','result','خیر','lt',via=((790,800),(790,1275),(600,1275)),label_pos=(817,842))
    d.edge('lesson','lessonvalid'); d.correction('lessonvalid',1015,'lesson',910,'نمایش خطای زمان یا شماره')
    d.edge('lessonvalid','savelesson','بله')
    d.fail('savelesson',1120,'خطای ذخیره جلسه؛|دوره و جلسه‌های قبلی|باقی می‌مانند','خطا')
    d.edge('savelesson','more','جلسه بعدی','br',via=((600,1190),(1144,1190),(1144,800)),label_pos=(1065,1177))
    d.edge('result','end')
    return d


def enrollment():
    d=Diagram('دانشجو')
    for args in [
        ('start',1000,115,'شروع','start',True,140),
        ('request',1000,205,'انتخاب دوره و|درخواست ثبت‌نام','action',True),
        ('role',600,315,'کاربر پروفایل|دانشجو دارد؟','decision'),
        ('exists',600,440,'دوره هنوز|وجود دارد؟','decision'),
        ('duplicate',600,565,'قبلاً در این دوره|ثبت‌نام کرده است؟','decision'),
        ('capacity',600,690,'ظرفیت باقی‌مانده|وجود دارد؟','decision'),
        ('save',600,815,'تلاش برای ذخیره ثبت‌نام یکتا|پس از بررسی نهایی ظرفیت'),
        ('saved',600,940,'ذخیره ثبت‌نام|موفق بود؟','decision'),
        ('confirm',600,1065,'نمایش تأیید و دوره|در فهرست دوره‌های دانشجو'),
        ('end',600,1180,'پایان موفق','end',False,210),
    ]: d.node(*args)
    d.edge('start','request');d.edge('request','role')
    d.fail('role',315,'اعلام عدم مجوز ثبت‌نام');d.edge('role','exists','بله')
    d.fail('exists',440,'اعلام در دسترس نبودن دوره');d.edge('exists','duplicate','بله')
    d.fail('duplicate',565,'اعلام ثبت‌نام قبلی','بله');d.edge('duplicate','capacity','خیر')
    d.fail('capacity',690,'اعلام تکمیل ظرفیت');d.edge('capacity','save','بله')
    d.edge('save','saved');d.fail('saved',940,'اعلام خطای ذخیره یا|تداخل ثبت‌نام هم‌زمان')
    d.edge('saved','confirm','بله');d.edge('confirm','end')
    return d


def evaluation():
    d=Diagram('مدرس')
    for args in [
        ('start',1000,115,'شروع','start',True,140),
        ('request',1000,195,'انتخاب دوره برای ارزیابی','action',True),
        ('exists',600,290,'دوره هنوز|وجود دارد؟','decision'),
        ('owner',600,400,'کاربر مدرس|همین دوره است؟','decision'),
        ('any',600,510,'دوره دانشجوی|ثبت‌نام‌شده دارد؟','decision'),
        ('list',600,615,'نمایش ثبت‌نام‌های دوره'),
        ('select',1000,710,'انتخاب دانشجو از|ثبت‌نام‌های دوره','action',True),
        ('enrolled',600,810,'ثبت‌نام هنوز موجود|و متعلق به همین دوره است؟','decision'),
        ('input',1000,915,'ورود نمره یا|متن ارزیابی','action',True),
        ('valid',600,1020,'نمره خالی یا|از صفر تا بیست با حداکثر|دو رقم اعشار است؟','decision'),
        ('save',600,1130,'ذخیره نمره یا متن ارزیابی|روی ثبت‌نام همان دانشجو'),
        ('confirm',600,1290,'نمایش تأیید ثبت ارزیابی'),
        ('end',600,1390,'پایان موفق','end',False,210),
    ]: d.node(*args)
    d.edge('start','request');d.edge('request','exists')
    d.fail('exists',290,'اعلام نبود دوره');d.edge('exists','owner','بله')
    d.fail('owner',400,'اعلام عدم دسترسی');d.edge('owner','any','بله')
    d.fail('any',510,'نمایش فهرست خالی');d.edge('any','list','بله')
    d.edge('list','select');d.edge('select','enrolled')
    d.fail('enrolled',810,'اعلام نبود ثبت‌نام معتبر');d.edge('enrolled','input','بله',label_pos=(625,875))
    d.edge('input','valid');d.correction('valid',1020,'input',915,'نمایش خطای نمره')
    d.edge('valid','save','بله');d.fail('save',1130,'اعلام خطای ذخیره؛|ارزیابی قبلی حفظ می‌شود','خطا')
    d.edge('save','confirm','موفق');d.edge('confirm','end')
    return d


PROCESSES = [
    dict(slug='01-course-planning', title='برنامه‌ریزی دوره و جلسه‌ها', role='مدرس و سامانه؛ مدیر سایت مسئول فراهم بودن موضوع‌ها است.',
         goal='تبدیل مشخصات دوره و برنامه جلسه‌های مدرس به یک دوره با جلسه‌های مرتبط و معتبر.',
         steps='کنترل نقش و وجود موضوع ← دریافت مشخصات دوره ← اعتبارسنجی و ذخیره دوره ← دریافت و اعتبارسنجی هر جلسه ← تکرار تا تکمیل برنامه ← نمایش نتیجه.',
         rules='ظرفیت حداقل یک نفر، هزینه نامنفی، پایان دوره و جلسه پس از شروع و شماره جلسه از یک و یکتا در همان دوره است. داشتن جلسه الزامی نیست. خطای ثبت یک جلسه، دوره و جلسه‌های قبلی را حذف نمی‌کند. هم‌پوشانی جلسه‌ها در مدل فعلی کنترل نمی‌شود.', build=planning),
    dict(slug='02-course-enrollment', title='ثبت‌نام دانشجو در دوره', role='دانشجو و سامانه.',
         goal='ایجاد یک ثبت‌نام یکتا برای دانشجوی واجد شرایط در دوره‌ای که ظرفیت باقی‌مانده دارد.',
         steps='دریافت درخواست ← بررسی نقش و وجود دوره ← کنترل ثبت‌نام تکراری ← کنترل ظرفیت ← ذخیره ثبت‌نام ← نمایش تأیید و افزودن به دوره‌های دانشجو.',
         rules='ظرفیت باقی‌مانده = ظرفیت دوره منهای تعداد ثبت‌نام‌ها. بررسی ظرفیت و ذخیره باید در یک تراکنش با قفل مناسب انجام شوند. کنترل ظرفیت یک توسعه پیشنهادی است و هنوز پیاده‌سازی نشده؛ یکتایی دانشجو و دوره در پایگاه داده اعمال شده است. پرداخت در دامنه این فرآیند نیست.', build=enrollment),
    dict(slug='03-student-evaluation', title='ارزیابی دانشجوی ثبت‌نام‌شده', role='مدرسِ همان دوره و سامانه؛ دانشجو دریافت‌کننده نتیجه ارزیابی است.',
         goal='ثبت نمره یا بازخورد مدرس برای یک دانشجوی ثبت‌نام‌شده، با کنترل مالکیت دوره و اعتبار نمره.',
         steps='انتخاب دوره ← کنترل وجود دوره و مجوز مدرس ← نمایش ثبت‌نام‌ها ← انتخاب دانشجو ← بررسی ثبت‌نام ← ورود و اعتبارسنجی ارزیابی ← ذخیره و اعلام نتیجه.',
         rules='نمره اختیاری، از صفر تا بیست و با حداکثر دو رقم اعشار است. نمره خالی با صفر تفاوت دارد؛ متن ارزیابی نیز اختیاری است. ارزیابی در رکورد ثبت‌نام همان دانشجو و همان دوره ذخیره می‌شود. کنترل مالکیت در صفحه‌های عمومی فازهای بعد اجرا خواهد شد.', build=evaluation),
]


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    pages=[]
    for i,p in enumerate(PROCESSES,1):
        svg=p['build']().svg()
        (OUT/(p['slug']+'.svg')).write_text(svg,encoding='utf-8')
        pages.append(f'''<article class="page" id="p{i}">
        <header><span>سامانه مدیریت دوره‌های آموزشی · فاز اول</span><span>نمودار فرآیندهای اصلی / ۰{i}</span></header>
        <h1>{p['title']}</h1>
        <section class="intro"><p><b>هدف:</b> {p['goal']}</p><p><b>نقش‌های درگیر:</b> {p['role']}</p><p><b>مراحل اصلی:</b> {p['steps']}</p></section>
        <div class="diagram">{svg}</div>
        <section class="rules"><b>قواعد و مسیرهای جایگزین:</b> {p['rules']}</section>
        <footer><p>راهنما: مستطیل = فعالیت · لوزی = تصمیم · بیضی = شروع/پایان · پیکان برچسب‌دار = مسیر جایگزین. خطای قابل اصلاح به ورود اطلاعات برمی‌گردد.</p>
        <p>نمودار، رفتار طراحی‌شده وب‌اپلیکیشن است. در فاز اول مدل‌ها و پنل مدیر موجودند؛ صفحه‌های عمومی و کنترل دسترسی این مسیرها هنوز پیاده‌سازی نشده‌اند.</p></footer>
        </article>''')
    import entity_relationships
    erd = entity_relationships.svg()
    (OUT/'04-entity-relationships.svg').write_text(erd,encoding='utf-8')
    pages.append(entity_relationships.page(erd))
    html='''<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>نمودار فرآیندها و روابط مدل‌ها | مدیریت دوره‌های آموزشی</title><style>
    *{box-sizing:border-box} body{margin:0;background:#e8edf3;color:#203650;font-family:Tahoma,Arial,sans-serif}
    .page{width:1190px;height:1920px;margin:24px auto;background:white;padding:28px;overflow:hidden;position:relative}
    header{display:flex;justify-content:space-between;color:#5e7388;font-size:15px;margin:0 18px 18px}
    h1{font-size:34px;margin:0 18px 17px;color:#1c3d5d}.intro{font-size:18px;line-height:1.8;margin:0 18px;height:155px}
    p{margin:3px 0}.diagram{height:1340px;width:100%;}.diagram svg{width:100%;height:100%;display:block}
    .rules{font-size:17px;line-height:1.9;background:#f3f6fa;border-radius:10px;padding:13px 18px;margin:5px 18px 12px}
    footer{font-size:14px;line-height:1.8;color:#5a6c80;margin:0 18px}
    @media print{@page{size:A3 portrait;margin:0}body{background:white}.page{margin:0;width:297mm;height:420mm;page-break-after:always;padding:7mm}.page:last-child{page-break-after:auto}.diagram{height:313mm}.intro{height:37mm}h1{font-size:8mm}header,footer{font-size:3mm}.intro,.rules{font-size:3.8mm}}
    </style></head><body>'''+''.join(pages)+'</body></html>'
    (OUT/'process-diagrams.html').write_text(html,encoding='utf-8')
    print('Built 3 process diagrams, an ERD and standalone HTML report.')


def pdf():
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A3
    target=ROOT/'output'/'pdf'/'educourse-phase1-diagrams-checked.pdf'
    target.parent.mkdir(parents=True, exist_ok=True)
    c=canvas.Canvas(str(target),pagesize=A3)
    c.setTitle('EduCourse - Processes and Entity Relationships')
    c.setAuthor('EduCourse')
    for i in range(1,5):
        img=TMP/f'page-{i}.png'
        if not img.is_file(): raise FileNotFoundError(img)
        c.bookmarkPage(f'process-{i}')
        c.addOutlineEntry(['Course planning','Course enrollment','Student evaluation','Entity relationships'][i-1],f'process-{i}')
        c.drawImage(str(img),0,0,width=A3[0],height=A3[1],preserveAspectRatio=True,anchor='c')
        c.showPage()
    c.save()
    print(target)
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    writer.add_page(PdfReader(target).pages[3])
    erd_target = target.with_name('educourse-entity-relationships-checked.pdf')
    with erd_target.open('wb') as stream:
        writer.write(stream)
    print(erd_target)


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--pdf',action='store_true');args=parser.parse_args()
    pdf() if args.pdf else build()
