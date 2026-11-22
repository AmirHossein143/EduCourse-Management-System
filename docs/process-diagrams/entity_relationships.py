"""ERD matching accounts, courses and enrollments models."""
from html import escape


def svg():
    parts=[]

    def text(x,y,value,size=20,css=''):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" class="{css}">{escape(value)}</text>')

    def entity(x,y,width,title,subtitle,fields):
        height=90+len(fields)*32
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="12" fill="#f3f7fb" stroke="#4b7097" stroke-width="2"/>')
        parts.append(f'<path d="M{x+12} {y} H{x+width-12} Q{x+width} {y} {x+width} {y+12} V{y+72} H{x} V{y+12} Q{x} {y} {x+12} {y}" fill="#253e5b"/>')
        text(x+width/2,y+29,title,24,'title')
        text(x+width/2,y+57,subtitle,18,'title fa')
        for i,field in enumerate(fields): text(x+16,y+102+i*32,field,19,'field')

    def relation(points,name,label,one,many):
        coords=' '.join(f'{x},{y}' for x,y in points)
        parts.append(f'<polyline points="{coords}" fill="none" stroke="#4b7097" stroke-width="2.5"/>')
        text(*label,name,20,'label')
        text(*one[0],one[1],21,'label cardinal')
        text(*many[0],many[1],21,'label cardinal')

    relation([(200,288),(200,390)],'One-to-One',(200,345),((222,314),'1'),((230,378),'0..1'))
    relation([(990,256),(990,390)],'One-to-Many',(990,330),((1015,285),'1'),((1025,375),'0..*'))
    relation([(340,465),(850,465)],'One-to-Many | teaches',(595,445),((365,492),'1'),((815,492),'0..*'))
    relation([(200,640),(200,1060)],'One-to-Many',(200,850),((224,670),'1'),((230,1045),'0..*'))
    relation([(990,704),(990,1060)],'One-to-Many',(990,900),((1015,734),'1'),((1025,1045),'0..*'))
    relation([(440,1210),(650,1210),(650,650),(850,650)],'One-to-Many',(650,1010),((818,633),'1'),((475,1190),'0..*'))
    entity(60,70,280,'User','کاربر؛ فیلدهای منتخب',['id [PK]','username [UNIQUE]','email','password (hashed)'])
    entity(60,390,280,'Profile','پروفایل کاربر',['id [PK]','user_id [FK, UNIQUE]','role: instructor/student','phone','bio'])
    entity(850,70,280,'Category','موضوع دوره',['id [PK]','name [UNIQUE]','description'])
    entity(850,390,280,'Course','دوره آموزشی',['id [PK]','instructor_id [FK]','category_id [FK]','title / description','capacity / price','start_time / end_time','created_at'])
    entity(850,1060,280,'Lesson','جلسه دوره',['id [PK]','course_id [FK]','number / title','start_time / end_time','description','UNIQUE(course_id, number)'])
    entity(60,1060,380,'Enrollment','ثبت‌نام و ارزیابی',['id [PK]','student_id [FK -> Profile]','course_id [FK -> Course]','enrolled_at','grade (nullable)','evaluation','UNIQUE(student_id, course_id)'])
    parts.append('<rect x="45" y="1430" width="1100" height="135" rx="14" fill="#eef9f7" stroke="#27786d"/>')
    text(595,1464,'رابطه مفهومی دانشجو و دوره',23,'fa')
    text(205,1522,'Student (Profile)',23)
    text(995,1522,'Course',23)
    parts.append('<path d="M345 1515 H850" fill="none" stroke="#27786d" stroke-width="2.5" stroke-dasharray="9 6"/>')
    text(595,1505,'Many-to-Many via Enrollment',22,'label')
    text(377,1545,'0..*',21)
    text(820,1545,'0..*',21)
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="1190" height="1600" viewBox="0 0 1190 1600" role="img">
    <title>Entity Relationship Diagram - EduCourse</title>
    <style>text{font-family:Tahoma,Arial,sans-serif;text-anchor:middle;direction:ltr;fill:#203650}.fa{direction:rtl;unicode-bidi:plaintext}.title{fill:white}.field{text-anchor:start}.label{paint-order:stroke;stroke:white;stroke-width:8px;stroke-linejoin:round}.cardinal{font-weight:bold}</style>
    '''+''.join(parts)+'</svg>'


def page(erd):
    return f'''<article class="page" id="p4">
    <header><span>سامانه مدیریت دوره‌های آموزشی · فاز اول</span><span>نمودار موجودیت–رابطه / ۰۴</span></header>
    <h1>روابط مدل‌ها و نوع ارتباط‌ها (ERD)</h1>
    <section class="intro"><p><b>هدف:</b> نمایش ساختار داده و رابطه‌های یک‌به‌یک، یک‌به‌چند و چندبه‌چند مطابق مدل‌های پروژه.</p>
    <p>یک‌به‌یک: کاربر و پروفایل. یک‌به‌چند: مدرس و دوره‌ها، موضوع و دوره‌ها، دوره و جلسه‌ها، دانشجو و ثبت‌نام‌ها، دوره و ثبت‌نام‌ها.</p>
    <p><b>چندبه‌چند:</b> دانشجو و دوره از طریق مدل واسط <bdi>Enrollment</bdi>؛ در مدل فعلی، این رابطه با دو کلید خارجی پیاده‌سازی شده است.</p></section>
    <div class="diagram">{erd}</div>
    <section class="rules"><b>تعداد رابطه‌ها:</b> <bdi>1</bdi> یعنی دقیقاً یک؛ <bdi>0..1</bdi> یعنی صفر یا یک؛ <bdi>0..*</bdi> یعنی صفر تا چند. هر پروفایل دقیقاً یک کاربر دارد، ولی کاربر می‌تواند هنوز پروفایل نداشته باشد. مدرس و دانشجو دو نقش از مدل <bdi>Profile</bdi> هستند، نه دو جدول مستقل.</section>
    <footer><p><bdi>PK</bdi> = کلید اصلی؛ <bdi>FK</bdi> = کلید خارجی؛ <bdi>UNIQUE</bdi> = یکتا. زوج دانشجو و دوره و زوج دوره و شماره جلسه یکتا هستند.</p>
    <p>تمام فیلدهای پنج مدل اختصاصی آمده‌اند؛ فیلدهای هم‌گروه با / جدا شده‌اند. از User آماده Django فقط فیلدهای منتخب نمایش داده شده‌اند؛ جدول‌های داخلی احراز هویت و مجوزها خارج از این نمای دامنه‌اند.</p>
    <p>خطوط پیوسته، رابطه‌های فیزیکی و خط‌چین، نمایش مفهومی چندبه‌چند از طریق جدول واسط است.</p></footer>
    </article>'''
