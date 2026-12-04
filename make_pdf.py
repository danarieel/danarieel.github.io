import os
import sys
from xml.sax.saxutils import escape

from bs4 import BeautifulSoup
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus.doctemplate import LayoutError
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'index.html')

FONT_SETS = [
    ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
    ('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'),
    ('C:/Windows/Fonts/arial.ttf', 'C:/Windows/Fonts/arialbd.ttf'),
]

for reg, bold in FONT_SETS:
    if os.path.exists(reg) and os.path.exists(bold):
        pdfmetrics.registerFont(TTFont('R', reg, asciiReadable=True))
        pdfmetrics.registerFont(TTFont('B', bold, asciiReadable=True))
        break
else:
    paths = "\n".join([f"- {r} / {b}" for r, b in FONT_SETS])
    raise RuntimeError(f"Не найден шрифт с кириллицей. Проверены пути:\n{paths}")

WHITE = HexColor('#E8E6E1')
DIM = HexColor('#9AA0A6')
ACCENT = HexColor('#E0A030')
BG = HexColor('#0D0F12')
LINE = HexColor('#2A2E35')

with open(SRC, encoding='utf-8') as f:
    soup = BeautifulSoup(f.read(), 'html.parser')


def T(el, l):
    """Возвращает текст элемента с учетом языка (data-ru для RU)."""
    t = el.get('data-ru') if (l == 'ru' and el.has_attr('data-ru')) else el.get_text(' ', strip=True)
    return escape(t.strip())


def sec(*names):
    """Находит секцию по тексту заголовка h2."""
    for x in soup.find_all('section'):
        h2 = x.find('h2')
        if h2 and h2.get_text(strip=True) in names:
            return x
    return None


def build(l, out, scale=1.0):
    """Собирает PDF-документ из HTML-данных с заданным масштабом шрифта."""
    def st(n, **k):
        return ParagraphStyle(n, fontName=k.pop('f', 'R'), fontSize=k.pop('s', 9.3) * scale,
                              leading=k.pop('ld', 12.4) * scale, textColor=k.pop('c', WHITE), **k)

    small = st('s', c=DIM, s=9, ld=12)
    h2 = st('h', f='B', s=8, c=ACCENT, spaceBefore=14, spaceAfter=4, ld=10)
    bul = st('bl', leftIndent=10, bulletIndent=0, spaceBefore=2.5, c=WHITE, ld=12.2, bulletFontName='R')

    def head(t):
        """Формирует заголовок секции."""
        return [Paragraph(t.upper(), h2), HRFlowable(width='100%', thickness=.5, color=LINE, spaceAfter=6)]

    def entries(section):
        """Парсит статьи (проекты, опыт) и возвращает список элементов для PDF."""
        flow = []
        arts = section.find_all('article')
        for i, job in enumerate(arts):
            if i > 0:
                flow.append(Spacer(1, 8))
            
            h3 = job.find('h3')
            has_date = job.find('span', class_='date')
            
            h3_content = T(h3, l)
            a_tag = h3.find('a')
            if a_tag:
                href = a_tag.get('href')
                text = a_tag.get('data-ru') if (l == 'ru' and a_tag.has_attr('data-ru')) else a_tag.get_text(strip=True)
                h3_content = f'<link href="{href}"><font color="#E0A030">{escape(text)}</font></link>'

            if has_date:
                row = Table([[Paragraph(h3_content, st('j', f='B')),
                              Paragraph(T(has_date, l), st('d', c=DIM, s=8.5, alignment=2))]],
                            colWidths=[None, 40 * mm])
            else:
                row = Table([[Paragraph(h3_content, st('j', f='B'))]], colWidths=[None])
            
            row.setStyle(TableStyle([('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                                     ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
            flow += [row]
            co = job.find('p', class_='co')
            if co is not None:
                flow += [Paragraph(T(co, l), small)]
            flow += [Paragraph(T(li, l), bul, bulletText='–') for li in job.find_all('li')]
        return flow

    name = ' '.join(T(x, l) for x in soup.find('h1').find_all('span'))
    site = 'Site' if l == 'en' else 'Сайт'
    
    projects_label = 'Projects' if l == 'en' else 'Проекты'
    header_text = (
        f"<link href='mailto:qbwrkr@gmail.com'>qbwrkr@gmail.com</link>  |  "
        f"<link href='https://t.me/qbwrkr'>Telegram: @qbwrkr</link>  |  "
        f"<link href='https://github.com/danarieel?tab=repositories'>{projects_label}: github.com/danarieel</link>  |  "
        f"<link href='https://danarieel.github.io'>{site}: danarieel.github.io</link>"
    )

    H = [Paragraph(name, st('n', f='B', s=22, ld=25, c=WHITE)),
         Paragraph(T(soup.find('p', class_='role'), l), st('r', c=DIM, s=10, ld=13, spaceBefore=2)),
         Paragraph(header_text, st('c', c=DIM, s=8.0, spaceBefore=3)),
         Spacer(1, 5), HRFlowable(width='100%', thickness=1.6, color=ACCENT, spaceAfter=0), Spacer(1, 4)]

    P = []
    profile = sec('Profile')
    P += head(T(profile.find('h2'), l))
    raw = profile.find('p', class_='profile')
    text = (raw.get('data-ru') if l == 'ru' else raw.get_text()).strip()
    for para in text.split('\n\n'):
        P.append(Paragraph(escape(' '.join(para.split())), st('p', ld=13.4, spaceAfter=3)))

    M = []
    # Projects в PDF не выводим — они есть на сайте и в GitHub.
    # Ссылка на сайт и репозитории уже в шапке (header_text).
    exp = sec('Experience')
    if exp is not None:
        M += head(T(exp.find('h2'), l)) + entries(exp)

    Sd = []
    sk = sec('Skills')
    if sk is not None:
        Sd += head(T(sk.find('h2'), l))
        for kv in sk.find_all('div', class_='kv'):
            a, b = kv.find_all('span', recursive=False)
            Sd += [Paragraph(T(a, l), st('k', c=DIM, s=8, ld=10, spaceBefore=3)), Paragraph(T(b, l), st('v', s=9.1, ld=11.8))]
    ed = sec('Education')
    if ed is not None:
        Sd += head(T(ed.find('h2'), l))
        for kv in ed.find_all('div', class_='kv'):
            y, n, p = kv.find_all('span', recursive=False)
            Sd += [Paragraph(T(y, l), st('k', c=DIM, s=8, ld=10)), Paragraph(T(n, l), st('v', s=9.1, ld=11.8)), Paragraph(T(p, l), small)]
    courses_sec = sec('Courses')
    if courses_sec is not None:
        Sd += head(T(courses_sec.find('h2'), l))
        for kv in courses_sec.find_all('div', class_='kv'):
            y, n, p = kv.find_all('span', recursive=False)
            Sd += [Paragraph('%s · %s' % (T(y, l), T(p, l)), st('k', c=DIM, s=8, ld=10, spaceBefore=3)),
                   Paragraph(T(n, l), st('v', s=9.1, ld=11.8))]

    W = A4[0] - 28 * mm - 12

    profile_t = Table([[P]], colWidths=[W], hAlign='LEFT')
    profile_t.setStyle(TableStyle([('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                                   ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))

    body_t = Table([[M, Sd]], colWidths=[W - 54 * mm, 54 * mm], hAlign='LEFT')
    body_t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                                ('RIGHTPADDING', (0, 0), (0, 0), 14), ('RIGHTPADDING', (1, 0), (1, 0), 0),
                                ('TOPPADDING', (0, 0), (-1, -1), 0)]))

    def _dark_bg(canvas, doc_):
        """Заливает фон страницы темным цветом."""
        canvas.saveState()
        canvas.setFillColor(BG)
        canvas.rect(0, 0, A4[0], A4[1], stroke=0, fill=1)
        canvas.restoreState()

    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm,
                            topMargin=12 * mm, bottomMargin=10 * mm,
                            title='Vitaly Vasilchenko — CV' if l == 'en' else 'Васильченко Виталий — резюме',
                            author='Vitaly Vasilchenko')
    doc.build(H + [profile_t, Spacer(1, 14), body_t], onFirstPage=_dark_bg, onLaterPages=_dark_bg)

    return len(PdfReader(out).pages)


def build_fit(l, out):
    """Подбирает масштаб шрифта для размещения на 1 странице."""
    scale = 1.0
    while True:
        try:
            pages = build(l, out, scale)
        except LayoutError:
            pages = 2  # блок не помещается на страницу целиком — уменьшаем масштаб
        if pages == 1 or scale <= 0.80:
            break
        scale = round(scale - 0.02, 2)
    
    if pages > 1:
        sys.exit(f"Ошибка: {os.path.basename(out)} занимает {pages} стр. Уменьшите текст или масштаб.")
    
    print('%s: %d стр., масштаб шрифта %.2f' % (os.path.basename(out), pages, scale))


if __name__ == '__main__':
    build_fit('en', os.path.join(HERE, 'vitalyv_cv_en.pdf'))
    build_fit('ru', os.path.join(HERE, 'vitalyv_cv_ru.pdf'))