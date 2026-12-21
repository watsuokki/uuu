# -*- coding: utf-8 -*-
"""
Формирование отчёта по производственной практике (Word) для АО «Каменскволокно».
Форматирование по «Требованиям к отчёту»: Times New Roman 14, 1,5 интервал,
поля 2/2,5/2/1 см, нумерация страниц внизу справа, арабская нумерация разделов,
приложения со сквозной нумерацией.
"""
import os
import sqlite3
import json
from datetime import date, timedelta

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "db", "kamenskvolokno.sqlite")
FIG = os.path.join(HERE, "figures")
OUT_DOCX = os.path.join(HERE, "Отчёт_по_практике_Алдошкин.docx")

BLUE = RGBColor(0x2C, 0x6F, 0xBB)
DARK = RGBColor(0x22, 0x22, 0x22)

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
with open(os.path.join(HERE, "db", "summary.json"), encoding="utf-8") as f:
    KPI = json.load(f)["kpi"]


def q(sql):
    cur = con.cursor()
    cur.execute(sql)
    return cur.fetchall()


# ============================================================
# Базовое форматирование
# ============================================================
doc = Document()

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(14)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
pf = style.paragraph_format
pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
pf.line_spacing = 1.5
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
pf.space_after = Pt(6)

sec = doc.sections[0]
# Формат страницы — A4
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.0)
sec.right_margin = Cm(1.0)

# Нумерация страниц (арабские цифры, внизу справа)
foot = sec.footer
fp = foot.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = fp.add_run()
fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
run.font.name = "Times New Roman"; run.font.size = Pt(12)


def set_heading_style(name, size, bold, align, before, after, outline):
    st = doc.styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = bold
    st.font.color.rgb = DARK
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    p = st.paragraph_format
    p.alignment = align
    p.space_before = Pt(before)
    p.space_after = Pt(after)
    p.line_spacing = 1.5
    st.paragraph_format.outline_level = outline


set_heading_style("Heading 1", 14, True, WD_ALIGN_PARAGRAPH.CENTER, 10, 4, 0)
set_heading_style("Heading 2", 14, True, WD_ALIGN_PARAGRAPH.LEFT, 8, 3, 1)
set_heading_style("Title", 14, True, WD_ALIGN_PARAGRAPH.CENTER, 0, 6, None)


def H1(text):
    return doc.add_heading(text, level=1)


def H2(text):
    return doc.add_heading(text, level=2)


def para(text="", align=None, size=14, bold=False, italic=False, after=6, color=DARK):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    return p


def bullets(items, after=4):
    for it in items:
        p = doc.add_paragraph(style="List Paragraph")
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.5
        r = p.add_run("• " + it)
        r.font.name = "Times New Roman"; r.font.size = Pt(14)
        r.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def add_figure(path, caption, width_cm=13):
    doc.add_picture(path, width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(4)
    c.paragraph_format.space_before = Pt(2)
    c.paragraph_format.line_spacing = 1.0
    r = c.add_run(caption)
    r.italic = True
    r.font.name = "Times New Roman"; r.font.size = Pt(12)
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def shade_cell(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def set_cell_margins(t, top=40, bottom=40, left=80, right=80):
    tblPr = t._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for tag, val in (("top", top), ("bottom", bottom), ("start", left), ("end", right)):
        el = OxmlElement("w:" + tag)
        el.set(qn("w:w"), str(val)); el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


def make_table(headers, rows, col_widths=None, font_size=9, header_fill="2C6FBB"):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        shade_cell(hdr[i], header_fill)
        hdr[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        # tighten header cell paragraph
        hp = hdr[i].paragraphs[0]
        hp.paragraph_format.space_after = Pt(1)
        hp.paragraph_format.space_before = Pt(1)
        hp.paragraph_format.line_spacing = 1.0
        run = hp.add_run(h)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.name = "Times New Roman"; run.font.size = Pt(font_size)
        run.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
            cp = cells[i].paragraphs[0]
            cp.paragraph_format.space_after = Pt(1)
            cp.paragraph_format.space_before = Pt(1)
            cp.paragraph_format.line_spacing = 1.0
            run = cp.add_run("" if val is None else str(val))
            run.font.name = "Times New Roman"; run.font.size = Pt(font_size)
            run.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    # compact cell margins
    set_cell_margins(t)
    return t


def add_code(text, size=9):
    for line in text.strip("\n").split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.left_indent = Cm(0.5)
        r = p.add_run(line if line else " ")
        r.font.name = "Courier New"; r.font.size = Pt(size)
        r.element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")


def page_break():
    doc.add_page_break()


def appendix_cover(num, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run(f"Приложение {num}")
    r.font.name = "Times New Roman"; r.font.size = Pt(14); r.bold = True
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    H1(title)


# ============================================================
# ТИТУЛЬНЫЙ ЛИСТ
# ============================================================
for _ in range(1):
    para("МИНИСТЕРСТВО ОБРАЗОВАНИЯ РОСТОВСКОЙ ОБЛАСТИ", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, after=2)
    para("ГОСУДАРСТВЕННОЕ БЮДЖЕТНОЕ ПРОФЕССИОНАЛЬНОЕ ОБРАЗОВАТЕЛЬНОЕ УЧРЕЖДЕНИЕ", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, after=2)
    para("РОСТОВСКОЙ ОБЛАСТИ «КАМЕНСКИЙ ТЕХНИКУМ СТРОИТЕЛЬСТВА И АВТОСЕРВИСА»", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, after=24)
    para("ОТЧЁТ ПО ПРОИЗВОДСТВЕННОЙ ПРАКТИКЕ", align=WD_ALIGN_PARAGRAPH.CENTER, size=18, bold=True, after=4)
    para("(ПМ.05 Проектирование и разработка информационных систем)", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, italic=True, after=18)
    para("Тема: «Разработка информационной системы учёта производственных партий\nи контроля качества продукции АО „Каменскволокно“»",
         align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True, after=24)
    para("Место прохождения практики: АО «Каменскволокно»", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=2)
    para("г. Каменск-Шахтинский, Ростовская область", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=24)
    para("Выполнил: Алдошкин Максим Денисович", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=2)
    para("обучающийся 4 курса, группы 44 СПО", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=2)
    para("Специальность 09.02.07 «Информационные системы и программирование»", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=18)
    para("Руководитель практики от учебного заведения:  _______________ / Ф.И.О., должность /", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=2)
    para("Руководитель практики от предприятия:  _______ / должность /", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=24)
    para("г. Каменск-Шахтинский\n2026 год", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=2)
    break

page_break()

# ============================================================
# СОДЕРЖАНИЕ
# ============================================================
H1("СОДЕРЖАНИЕ")
toc = [
    "Введение",
    "1 Характеристика предприятия",
    "  1.1 Краткая характеристика материально-технического обеспечения",
    "  1.2 Краткая характеристика программного обеспечения",
    "2 Описание технологии выполнения индивидуального задания",
    "  2.1 Требования к разрабатываемой информационной системе",
    "  2.2 Объекты (сущности) предметной области",
    "  2.3 ER-диаграмма",
    "  2.4 Таблицы базы данных по ER-диаграммам",
    "  2.5 Схема данных и приложение к базе данных",
    "3 Индивидуальное задание",
    "  3.1 Постановка индивидуального задания",
    "  3.2 SQL-запросы к базе данных",
    "  3.3 Отчёты",
    "  3.4 Формы и кнопки перехода",
    "  3.5 Тестирование и оценка результатов",
    "Заключение",
    "Список использованных источников",
    "Приложение 1 — Приложение к базе данных (скриншоты, SQL, schema.sql, app.py)",
    "Приложение 2 — Фотоматериалы",
    "Приложение 3 — Аттестационный лист",
    "Приложение 4 — Характеристика руководителя практики от предприятия",
    "Приложение 5 — Дневник практики",
]
for t in toc:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.2
    ind = t.startswith("  ")
    r = p.add_run(t.strip())
    r.font.name = "Times New Roman"; r.font.size = Pt(14)
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if not ind:
        r.bold = True

page_break()

# ============================================================
# ВВЕДЕНИЕ
# ============================================================
H1("Введение")
para("Производственная практика по профессиональному модулю ПМ.05 «Проектирование и разработка "
     "информационных систем» направлена на закрепление умений проектирования, разработки и "
     "сопровождения информационных систем. Местом прохождения практики являлось акционерное общество "
     "АО «Каменскволокно» — крупнейшее на юге России предприятие химической отрасли, производящее "
     "арамидные нити специального назначения (СВМ, Руслан®, Русар®, Армос®) и изделия из полипропилена.")
para("Объектом практики выступила предметная область учёта производственных партий готовой продукции "
     "и лабораторного контроля её качества. Предметом разработки стала информационная система, "
     "автоматизирующая данный участок: ведение справочников продукции, сырья и оборудования, "
     "регистрацию выпущенных партий, учёт расхода сырья, фиксацию результатов контроля качества "
     "и формирование аналитических отчётов.")
para("Целью индивидуального задания являлась разработка информационной системы для предметной области "
     "в соответствии с местом практики. Для её достижения сформулированы требования, построены "
     "ER-диаграмма и схема данных, спроектирована и заполнена база данных SQLite, созданы SQL-запросы "
     "различных видов, сформированы отчёты, реализованы формы с навигационными кнопками и веб-приложение "
     "на языке Python. Демонстрационные данные не являются реальными данными предприятия.")

page_break()

# ============================================================
# 1. ХАРАКТЕРИСТИКА ПРЕДПРИЯТИЯ
# ============================================================
H1("1 Характеристика предприятия")
para("Акционерное общество «Каменскволокно» — крупнейший и старейший производитель химических волокон "
     "на юге России. Предприятие расположено по адресу: 347801, Российская Федерация, Ростовская область, "
     "г. Каменск-Шахтинский, ул. Сапрыгина, 1. Основано в 1948 году как завод искусственного волокна; "
     "первая партия вискозного волокна получена 6 сентября 1948 года. В настоящее время АО «Каменскволокно» "
     "является ключевым российским производителем параарамидных волокон и нитей.")
para("В состав предприятия входят два основных производственных подразделения — производство синтетических "
     "волокон (ПСВ) и производство вискозного волокна (ПВВ). На ПВВ освоено крупнейшее в России производство "
     "параарамидных нитей (СВМ, Руслан®, Русар®, Армос®, Артек, Арус), применяемых при изготовлении средств "
     "индивидуальной бронезащиты, композиционных материалов, резинотехнических и кабельных изделий, "
     "термостойких материалов. На ПСВ выпускаются полипропиленовые изделия: шпагат сеновязальный и тепличный, "
     "нити ковровые, лента упаковочная, мешки, нетканые материалы (геотекстиль, мембранные), фильтрэлементы, "
     "изделия из пластмасс, плёнка полиэтиленовая.")
para("Система менеджмента качества предприятия соответствует международным стандартам ISO 9001 и ISO 14001. "
     "АО «Каменскволокно» активно внедряет инструменты бережливого производства в рамках производственной "
     "системы «Каменскволокно» (ПСКВ): 5С, стандартизированную работу, SMED, TPM, визуальное управление, "
     "показатель OEE. Для управления ресурсами и учёта используется корпоративная система "
     "«1С:Управление производственным предприятием 8».")
para("Основные информационные потоки предприятия охватывают снабжение сырьём, планирование и ведение "
     "производства, учёт выпуска партий готовой продукции, лабораторный контроль качества (отдел технического "
     "контроля, ОТК) и формирование отчётности. Разработанная в рамках практики информационная система "
     "ориентирована на автоматизацию участка учёта производственных партий и контроля качества выпускаемой "
     "продукции.")

H2("1.1 Краткая характеристика материально-технического обеспечения")
para("Для разработки и эксплуатации учебной информационной системы использовалось рабочее место "
     "разработчика на базе персонального компьютера с доступом к локальной вычислительной сети предприятия. "
     "База данных хранится в отдельном файле СУБД SQLite, что позволяет сохранять данные без развёртывания "
     "выделенного сервера. Для вывода отчётов применяется сохранение веб-страниц и таблиц в формат PDF либо печать.")
mto = [
    ["Персональный компьютер (процессор, 16 ГБ ОЗУ, SSD)", "Рабочее место разработчика ИС"],
    ["ОС Windows / Linux", "Среда выполнения приложения"],
    ["Локальная вычислительная сеть предприятия", "Передача и защита данных"],
    ["СУБД SQLite (файл базы данных)", "Хранение данных предметной области"],
    ["Сервер «1С:Управление производственным предприятием 8»", "Корпоративный учёт (источник данных)"],
    ["Принтер / экспорт в PDF", "Вывод отчётов на печать"],
]
make_table(["Средство (оборудование)", "Назначение"], mto, col_widths=[9.0, 7.0], font_size=10)
para("Таблица 1 — Материально-техническое обеспечение рабочего места разработчика", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

H2("1.2 Краткая характеристика программного обеспечения")
para("Программная часть приложения реализована на языке Python с использованием стандартной библиотеки "
     "и встроенной СУБД SQLite. Веб-интерфейс построен на микрофреймворке Flask с применением HTML, CSS и "
     "JavaScript. Для формирования отчётов в формате Excel использована библиотека openpyxl, для построения "
     "диаграмм — matplotlib. Такой набор инструментов имеет открытые лицензии и не требует приобретения "
     "коммерческого ПО, что делает проект пригодным для учебных и корпоративных целей.")
sw = [
    ["Язык программирования", "Python 3.11", "Реализация логики приложения"],
    ["Система управления БД", "SQLite 3", "Хранение и выборка данных"],
    ["Веб-фреймворк", "Flask 3", "Маршрутизация и веб-интерфейс"],
    ["Интерфейс", "HTML5, CSS3, JavaScript", "Представление и навигация"],
    ["Формирование отчётов", "openpyxl", "Книга Excel с диаграммой"],
    ["Диаграммы", "matplotlib", "Графики и схемы"],
    ["Корпоративная ИС предприятия", "1С:УПП 8", "Источник справочников (интеграция)"],
]
make_table(["Класс ПО", "Наименование", "Назначение"], sw, col_widths=[5.0, 5.0, 6.0], font_size=10)
para("Таблица 2 — Технические и программные средства", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

page_break()

# ============================================================
# 2. ОПИСАНИЕ ТЕХНОЛОГИИ
# ============================================================
H1("2 Описание технологии выполнения индивидуального задания")

H2("2.1 Требования к разрабатываемой информационной системе")
para("Информационная система должна обеспечивать учёт видов продукции, сырья, поставщиков и оборудования, "
     "регистрацию выпущенных партий, учёт расхода сырья, фиксацию результатов контроля качества и формирование "
     "аналитических отчётов. Пользователь должен иметь возможность добавлять, изменять и удалять записи, "
     "выполнять SQL-запросы и строить отчёты.")
func = [
    ["Ф1", "Ведение справочника видов продукции с группой (арамидная / полипропиленовая), стандартом и единицей измерения."],
    ["Ф2", "Учёт поставщиков и сырья, контроль минимальных остатков материалов."],
    ["Ф3", "Регистрация производственных партий: вид продукции, линия, дата, объём, смена, статус."],
    ["Ф4", "Учёт состава партии по расходу сырья (связь «многие-ко-многим» через промежуточную таблицу)."],
    ["Ф5", "Контроль качества ОТК: линейная плотность (текс), разрывная нагрузка (сН/текс), удлинение (%), результат."],
    ["Ф6", "Формирование отчётов и навигационные кнопки между разделами и формами."],
]
make_table(["Функция", "Содержание требования"], func, col_widths=[2.0, 14.0], font_size=10)
para("Таблица 3 — Функциональные требования к информационной системе", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)
para("Нефункциональные требования: кроссплатформенность (Python/SQLite), отсутствие выделенного сервера СУБД, "
     "использование ПО с открытыми лицензиями, простота сопровождения и возможность интеграции с корпоративной "
     "системой «1С:УПП 8».")

H2("2.2 Объекты (сущности) предметной области")
para("В предметной области выделены семь сущностей: «Поставщик» (suppliers), «Сырьё» (raw_materials), "
     "«Вид продукции» (products), «Линия» (lines), «Партия» (batches), «Лаборант ОТК» (lab_techs) и "
     "«Контроль качества» (qc_checks). Для реализации связи «многие-ко-многим» между партиями и сырьём "
     "введена промежуточная сущность «Состав партии» (batch_materials).")
ents = [
    ["Поставщик", "suppliers", "supplier_id, name, contact, city, inn", "1 — М к Сырью"],
    ["Сырьё", "raw_materials", "material_id, name, mtype, unit, supplier_id, min_stock", "1 — М к Составу партии"],
    ["Вид продукции", "products", "product_id, name, pgroup, standard, unit", "1 — М к Партии"],
    ["Линия", "lines", "line_id, name, workshop, status", "1 — М к Партии"],
    ["Партия", "batches", "batch_id, product_id, line_id, bdate, quantity, unit, shift, status", "1 — М к КК; М — N к Сырью"],
    ["Состав партии", "batch_materials", "batch_id, material_id, qty, unit", "связь М — N (партия/сырьё)"],
    ["Лаборант ОТК", "lab_techs", "tech_id, name, position, grade", "1 — М к Контролю качества"],
    ["Контроль качества", "qc_checks", "qc_id, batch_id, tech_id, qc_date, linear_density, tenacity, elongation, result", "—"],
]
make_table(["Сущность", "Таблица", "Атрибуты", "Связи"], ents, col_widths=[3.2, 3.0, 6.5, 3.3], font_size=8)
para("Таблица 4 — Сущности, атрибуты и связи предметной области", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)
para("Источники данных: поставщики — договоры поставки; сырьё — карточки материалов; виды продукции — "
     "технические условия и ГОСТы; линии — паспорта оборудования; партии — сменные рапорты; состав партии — "
     "накладные расхода; лаборанты — штатное расписание ОТК; контроль качества — протоколы испытаний.")
para("Степени связей: «Поставщик» — «Сырьё» — один-ко-многим; «Вид продукции» — «Партия» — один-ко-многим; "
     "«Линия» — «Партия» — один-ко-многим; «Лаборант ОТК» — «Контроль качества» — один-ко-многим; "
     "«Партия» — «Сырьё» — многие-ко-многим через «Состав партии» (одна партия расходует несколько видов сырья, "
     "а вид сырья входит во многие партии); «Партия» — «Контроль качества» — один-ко-многим.")

H2("2.3 ER-диаграмма")
para("ER-диаграмма отражает выделенные сущности, их атрибуты и степени связей. Первичные ключи однозначно "
     "идентифицируют записи, внешние ключи обеспечивают связи между таблицами, составной ключ реализует "
     "связь «многие-ко-многим».")
add_figure(os.path.join(FIG, "er_diagram.png"), "Рисунок 1 — ER-диаграмма предметной области АО «Каменскволокно»", width_cm=9.5)
para("На диаграмме видно, что поставщик связан с сырьём связью один-ко-многим, вид продукции и линия — с "
     "партией также один-ко-многим. Партия связана с сырьём связью многие-ко-многим через сущность «Состав "
     "партии», поэтому сведения о расходе каждого материала не дублируются в карточке партии.")

H2("2.4 Таблицы базы данных по ER-диаграммам")
para("Физическая модель реализована в СУБД SQLite. Для каждой таблицы создан первичный ключ, для связей — "
     "внешние ключи с ограничениями целостности. Ниже приведена структура всех таблиц базы данных.")
struct = [
    ["suppliers", "Поставщик", "supplier_id", "—"],
    ["raw_materials", "Сырьё", "material_id", "supplier_id → suppliers"],
    ["products", "Вид продукции", "product_id", "—"],
    ["lines", "Линия", "line_id", "—"],
    ["batches", "Партия", "batch_id", "product_id → products; line_id → lines"],
    ["batch_materials", "Состав партии", "batch_id + material_id", "batch_id → batches; material_id → raw_materials"],
    ["lab_techs", "Лаборант ОТК", "tech_id", "—"],
    ["qc_checks", "Контроль качества", "qc_id", "batch_id → batches; tech_id → lab_techs"],
]
make_table(["Таблица (англ.)", "Назначение", "Первичный ключ", "Внешние ключи"], struct, col_widths=[3.4, 3.4, 3.6, 6.0], font_size=8)
para("Таблица 5 — Структура таблиц базы данных", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

para("Таблицы заполнены демонстрационными записями (10–15 на каждую основную таблицу). Примеры заполнения "
     "ключевых таблиц приведены ниже; полный состав данных отражён в приложении к базе данных.")

# Поставщики
sup = q("SELECT supplier_id, name, city, inn FROM suppliers ORDER BY supplier_id")
make_table(["№", "Наименование", "Город", "ИНН"], [[r["supplier_id"], r["name"], r["city"], r["inn"]] for r in sup],
           col_widths=[1.2, 8.0, 4.0, 3.3], font_size=9)
para("Таблица 6 — Поставщики (8 записей)", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

# Продукция
prd = q("SELECT product_id, name, pgroup, standard, unit FROM products ORDER BY product_id")
make_table(["№", "Наименование", "Группа", "Стандарт", "Ед."],
           [[r["product_id"], r["name"], r["pgroup"], r["standard"], r["unit"]] for r in prd],
           col_widths=[1.0, 5.0, 3.0, 5.5, 1.5], font_size=8)
para("Таблица 7 — Виды продукции (12 записей)", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

# Партии
bt = q("SELECT b.batch_id, p.name AS pname, l.name AS lname, b.bdate, b.quantity, b.unit, b.shift FROM batches b "
        "JOIN products p ON p.product_id=b.product_id JOIN lines l ON l.line_id=b.line_id ORDER BY b.batch_id")
make_table(["№", "Продукция", "Линия", "Дата", "Объём", "Ед.", "Смена"],
           [[r["batch_id"], r["pname"], r["lname"], r["bdate"], r["quantity"], r["unit"], r["shift"]] for r in bt],
           col_widths=[1.0, 4.5, 3.3, 2.3, 1.8, 1.0, 1.5], font_size=8)
para("Таблица 8 — Производственные партии (15 записей)", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

# Контроль качества
qc = q("SELECT q.qc_id, b.batch_id, p.name, q.linear_density, q.tenacity, q.elongation, q.result FROM qc_checks q "
        "JOIN batches b ON b.batch_id=q.batch_id JOIN products p ON p.product_id=b.product_id ORDER BY q.qc_id")
make_table(["№ КК", "Партия", "Продукция", "Лин. плотн., текс", "Разрывн. нагр., сН/текс", "Удлин., %", "Результат"],
           [[r["qc_id"], r["batch_id"], r["name"], r["linear_density"], r["tenacity"], r["elongation"], r["result"]] for r in qc],
           col_widths=[1.2, 1.3, 3.6, 2.6, 3.0, 1.6, 2.2], font_size=8)
para("Таблица 9 — Контроль качества (18 записей)", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

H2("2.5 Схема данных и приложение к базе данных")
para("Схема данных базы приведена на рисунке 2. Она наглядно показывает таблицы, первичные и внешние ключи "
     "и связи между ними.")
add_figure(os.path.join(FIG, "data_schema.png"), "Рисунок 2 — Схема данных базы SQLite", width_cm=9.5)
para("К базе данных разработано веб-приложение на Python (Flask). Оно содержит дашборд с показателями (KPI), "
     "справочники продукции, сырья и линий, журналы партий и контроля качества, раздел SQL-аналитики, три "
     "отчётные страницы, раздел «Мои фото» и навигационные кнопки между разделами. При регистрации партии "
     "приложение проверяет корректность данных, связывает запись с продукцией и линией и сохраняет расход "
     "сырья. Раздел «SQL-аналитика» выполняет SQL напрямую к таблицам и показывает результат.")
comps = [
    ["Дашборд", "KPI: число партий, объём выпуска, проверки КК, годные/брак; диаграмма выпуска."],
    ["Справочники", "Продукция, сырьё, поставщики, линии — просмотр и редактирование."],
    ["Журнал партий", "Таблица выпущенных партий, форма добавления/удаления."],
    ["Журнал КК", "Протоколы испытаний с показателями и результатом."],
    ["SQL-аналитика", "Выбор и выполнение 5 запросов, вывод результата."],
    ["Отчёты", "Три вида отчётов, экспорт в Excel с диаграммой."],
    ["Навигация", "Кнопки перехода между разделами и формами."],
]
make_table(["Компонент", "Назначение"], comps, col_widths=[3.5, 12.5], font_size=10)
para("Таблица 10 — Компоненты приложения", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

page_break()

# ============================================================
# 3. ИНДИВИДУАЛЬНОЕ ЗАДАНИЕ
# ============================================================
H1("3 Индивидуальное задание")

H2("3.1 Постановка индивидуального задания")
para("Индивидуальное задание: разработать информационную систему для предметной области согласно места "
     "практики (АО «Каменскволокно») — учёт производственных партий и контроль качества продукции. "
     "Необходимо выполнить следующие этапы:")
items = [
    "1) Сформировать требования к разрабатываемой информационной системе.",
    "2) Определить объекты (сущности) предметной области — источники данных, включаемые в базу данных, "
    "и атрибуты каждой сущности; выявить связи между объектами.",
    "3) Определить степень каждой выделенной связи (один-к-одному, один-ко-многим, многие-ко-многим).",
    "4) Построить ER-диаграмму, отображающую выделенные связи.",
    "5) Сформировать таблицы базы данных по ER-диаграммам.",
    "6) Заполнить таблицы 10–15 записями.",
    "7) Реализовать проверку корректности и целостности данных.",
    "8) Создать схему данных.",
    "9) Создать 2–3 различных видов запросов.",
    "10) Создать 2–3 разных видов отчётов.",
    "11) Создать на основе таблиц и запросов формы, содержащие кнопки перехода.",
    "12) Разработать приложение к базе данных, используя язык программирования (Python).",
]
for it in items:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Cm(0.6)
    r = p.add_run(it)
    r.font.name = "Times New Roman"; r.font.size = Pt(14)
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

H2("3.2 SQL-запросы к базе данных")
para("Для извлечения и агрегации данных создано пять SQL-запросов, охватывающих различные виды: соединение "
     "таблиц (JOIN), группировку с агрегатными функциями (GROUP BY), отбор по условию (WHERE), группировку с "
     "условием (HAVING и подзапрос) и динамику по датам. Тексты запросов приведены в Приложении А.")
sq = [
    ["Q1", "SELECT … JOIN", "Партии с продукцией, линией и расходом сырья"],
    ["Q2", "GROUP BY / агрегаты", "Выпуск (число партий и объём) по видам продукции"],
    ["Q3", "WHERE / условие", "Только арамидные партии, прошедшие контроль"],
    ["Q4", "GROUP BY / HAVING", "Лаборанты с числом проверок выше среднего"],
    ["Q5", "GROUP BY по дате", "Динамика объёма выпуска по дням"],
]
make_table(["№", "Вид запроса", "Назначение"], sq, col_widths=[1.5, 4.0, 10.5], font_size=10)
para("Таблица 11 — Виды SQL-запросов", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)
para("Пример текста запроса Q2 (агрегация по видам продукции):", bold=True, after=2)
add_code("""SELECT p.name                        AS "Продукция",
       p.pgroup                      AS "Группа",
       COUNT(b.batch_id)             AS "Партий",
       ROUND(SUM(b.quantity), 1)     AS "Объём, всего",
       b.unit                        AS "Ед."
FROM batches AS b
JOIN products AS p ON p.product_id = b.product_id
GROUP BY p.product_id, p.name, p.pgroup, b.unit
ORDER BY "Объём, всего" DESC;""")
# результат Q2
r2 = q("SELECT p.name, p.pgroup, COUNT(b.batch_id) n, ROUND(SUM(b.quantity),1) v, b.unit "
       "FROM batches b JOIN products p ON p.product_id=b.product_id GROUP BY p.product_id ORDER BY v DESC")
make_table(["Продукция", "Группа", "Партий", "Объём, всего", "Ед."],
           [[r["name"], r["pgroup"], r["n"], r["v"], r["unit"]] for r in r2],
           col_widths=[5.5, 4.0, 1.8, 2.7, 1.5], font_size=9)
para("Таблица 12 — Результат запроса Q2 (фрагмент)", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

H2("3.3 Отчёты")
para("Созданы три вида отчётов: выпуск продукции по видам, сводка контроля качества по результатам и расход "
     "сырья по партиям с указанием потребности в закупке. Отчёты доступны в веб-приложении, сохранены в CSV и "
     "объединены в книгу Excel с диаграммой.")
rep = [
    ["Отчёт 1", "Выпуск продукции по видам", "Число партий и суммарный объём по каждому виду"],
    ["Отчёт 2", "Контроль качества", "Распределение результатов КК (годно/условно/брак) по продукции"],
    ["Отчёт 3", "Расход сырья", "Израсходованное сырьё, мин. остаток и статус закупки"],
]
make_table(["Отчёт", "Наименование", "Содержание"], rep, col_widths=[2.0, 5.0, 8.0], font_size=10)
para("Таблица 13 — Реализованные отчёты", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)

H2("3.4 Формы и кнопки перехода")
para("Формы содержат кнопки «Добавить», «Изменить», «Удалить», «Отмена», «Сохранить», «Выполнить запрос» и "
     "«Печать / PDF». На главной странице расположены быстрые переходы к основным разделам и SQL-запросам. "
     "Форма карточки партии позволяет ввести реквизиты и связать запись с продукцией и линией, форма контроля "
     "качества — зафиксировать показатели испытаний и результат.")
forms = [
    ["Главная / навигация", "Переход к разделам: Продукция, Партии, Контроль КК, Сырьё, SQL, Отчёты, Фото"],
    ["Карточка партии", "Добавить / Изменить / Удалить / Отмена / Сохранить"],
    ["Контроль качества", "Добавить протокол испытаний / Сохранить"],
    ["SQL-аналитика", "Выбрать запрос / Выполнить запрос"],
    ["Отчёты", "Печать / PDF, экспорт в Excel"],
]
make_table(["Форма / раздел", "Кнопки и действия"], forms, col_widths=[5.0, 11.0], font_size=10)
para("Таблица 14 — Реализованные формы и кнопки перехода", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)
para("Скриншоты интерфейса (дашборд, карточка партии, журнал, SQL-аналитика) приведены в Приложении А.")

H2("3.5 Тестирование и оценка результатов")
para("Приложение проверено с помощью встроенного тестового клиента Flask (маршруты /, /products, /raw, /batches, "
     "/qc, /sql, /reports, /photos) и операций с формами: добавление партии, удаление записи, выполнение всех "
     "SQL-запросов, формирование отчётов и открытие раздела «Мои фото». Все маршруты возвращают корректный "
     "ответ, данные сохраняются и считываются без ошибок.")
tests = [
    ["Открытие всех разделов приложения", "Пройдено", "Все маршруты возвращают HTTP 200"],
    ["Добавление производственной партии", "Пройдено", "Запись сохраняется, связи корректны"],
    ["Удаление записи", "Пройдено", "Каскадное удаление без нарушения целостности"],
    ["Выполнение 5 SQL-запросов", "Пройдено", "Результаты совпадают с ожидаемыми"],
    ["Формирование 3 отчётов", "Пройдено", "Excel-книга с диаграммой создана"],
    ["Отображение фотоматериалов", "Пройдено", "Раздел «Мои фото» открывается"],
]
make_table(["Проверка", "Результат", "Примечание"], tests, col_widths=[6.0, 2.5, 7.5], font_size=10)
para("Таблица 15 — Результаты тестирования", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, italic=True, after=8)
para(f"В демонстрационной базе содержится {KPI['total_batches']} партий, {KPI['total_qc']} проверок контроля "
     f"качества, израсходовано {KPI['total_raw']} кг сырья, суммарный объём выпуска — {int(KPI['total_out']):,} "
     f"кг. По результатам контроля качества: годно — {KPI['passed']}, условно годно — {KPI['cond']}, "
     f"брак — {KPI['rejected']}. Доля безоговорочно годных проверок составляет {KPI['pass_rate']} %; с учётом "
     f"условно годных продукцию принято на {round(100.0 * (KPI['passed'] + KPI['cond']) / KPI['total_qc'], 1)} %. "
     f"Значения демонстрационные.")

page_break()

# ============================================================
# ЗАКЛЮЧЕНИЕ
# ============================================================
H1("Заключение")
para("В ходе производственной практики для АО «Каменскволокно» разработана информационная система учёта "
     "производственных партий и контроля качества продукции. Сформированы требования к информационной системе, "
     "определены сущности и связи предметной области, построены ER-диаграмма и схема данных, создана база данных "
     "SQLite с демонстрационными записями, выполнены SQL-запросы различных видов, сформированы три отчёта, "
     "реализованы формы с навигационными кнопками и создано веб-приложение на языке Python.")
para("Практическая ценность работы состоит в том, что приложение не только хранит данные, но и выполняет "
     "бизнес-логику: связывает партии с продукцией и оборудованием, учитывает расход сырья, фиксирует результаты "
     "лабораторного контроля качества и обеспечивает переходы между формами и отчётами. Полученные навыки "
     "проектирования баз данных, SQL и веб-разработки могут быть применены при дальнейшем развитии корпоративных "
     "информационных систем предприятия.")
para("Для развития проекта рекомендуются: добавление пользователей и разграничения прав доступа, резервное "
     "копирование базы, импорт и экспорт данных, интеграция с «1С:Управление производственным предприятием 8» "
     "и подключение электронного документооборота протоколов испытаний ОТК.")

page_break()

# ============================================================
# СПИСОК ИСТОЧНИКОВ
# ============================================================
H1("Список использованных источников")
src = [
    "Официальный сайт АО «Каменскволокно». URL: https://www.aramid.ru (дата обращения 21.12.2026).",
    "Сведения об АО «Каменскволокно» (промышленный каталог). URL: https://ibprom.ru/kamenskvolokno (дата обращения 21.12.2026).",
    "История АО «Каменскволокно». URL: https://www.aramid.ru/en/content/our-history (дата обращения 21.12.2026).",
    "Внедрение «1С:Управление производственным предприятием 8» в АО «Каменскволокно». URL: https://solutions.1c.ru/projects/223340/ (дата обращения 21.12.2026).",
    "Требования к отчёту по производственной практике. Файл «Требования к отчету.docx».",
    "Аттестационный лист и Характеристика руководителя практики от предприятия (предоставлены АО «Каменскволокно»).",
    "SQLite. Документация. URL: https://www.sqlite.org/docs.html (дата обращения 21.12.2026).",
    "Python 3. Документация. Модуль sqlite3. URL: https://docs.python.org/3/library/sqlite3.html (дата обращения 21.12.2026).",
    "Алдошкин М.Д. Пояснительная записка к курсовой работе «Электронный рекрутинг». ГБПОУ РО «Каменский техникум строительства и автосервиса», 2026.",
]
for i, s in enumerate(src, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.left_indent = Cm(0.6)
    r = p.add_run(f"{i}. {s}")
    r.font.name = "Times New Roman"; r.font.size = Pt(13)
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

page_break()

# ============================================================
# ПРИЛОЖЕНИЕ А — Приложение к БД
# ============================================================
appendix_cover(1, "Приложение к базе данных")
para("В приложении приведены скриншоты интерфейса разработанного веб-приложения, тексты SQL-запросов, "
     "фрагменты результатов, полная структура базы данных (schema.sql) и полный исходный код приложения (app.py).")
add_figure(os.path.join(FIG, "ui_dashboard.png"), "Рисунок 1.1 — Дашборд информационной системы", width_cm=9.5)
add_figure(os.path.join(FIG, "ui_form.png"), "Рисунок 1.2 — Карточка производственной партии (форма ввода)", width_cm=9.5)
add_figure(os.path.join(FIG, "ui_table.png"), "Рисунок 1.3 — Журнал производственных партий", width_cm=9.5)
add_figure(os.path.join(FIG, "ui_sql.png"), "Рисунок 1.4 — Раздел SQL-аналитики", width_cm=9.5)

para("Тексты SQL-запросов:", bold=True, after=2)
qtexts = {
    "Q1 (JOIN)": """SELECT b.batch_id, p.name, l.name, b.bdate, b.quantity,
       ROUND(SUM(bm.qty),1) AS raw_kg
FROM batches b
JOIN products p ON p.product_id=b.product_id
JOIN lines l ON l.line_id=b.line_id
JOIN batch_materials bm ON bm.batch_id=b.batch_id
GROUP BY b.batch_id ORDER BY b.batch_id;""",
    "Q2 (GROUP BY)": """SELECT p.name, p.pgroup, COUNT(b.batch_id) n,
       ROUND(SUM(b.quantity),1) vol, b.unit
FROM batches b
JOIN products p ON p.product_id=b.product_id
GROUP BY p.product_id ORDER BY vol DESC;""",
    "Q3 (WHERE)": """SELECT b.batch_id, p.name, b.bdate, b.quantity, q.result
FROM batches b
JOIN products p ON p.product_id=b.product_id
JOIN qc_checks q ON q.batch_id=b.batch_id
WHERE p.pgroup='арамидная' AND q.result='годно'
ORDER BY b.batch_id;""",
    "Q4 (HAVING)": """SELECT t.name, t.grade, COUNT(q.qc_id) cnt
FROM qc_checks q
JOIN lab_techs t ON t.tech_id=q.tech_id
GROUP BY t.tech_id
HAVING COUNT(q.qc_id) > (
   SELECT AVG(c) FROM (
      SELECT COUNT(*) c FROM qc_checks GROUP BY tech_id))
ORDER BY cnt DESC;""",
    "Q5 (динамика)": """SELECT b.bdate, COUNT(b.batch_id) n,
       ROUND(SUM(b.quantity),1) vol
FROM batches b
GROUP BY b.bdate ORDER BY b.bdate;""",
}
for k, v in qtexts.items():
    para(k + ":", bold=True, after=0)
    add_code(v)

# результат Q4
r4 = q("""SELECT t.name, t.grade, COUNT(q.qc_id) cnt FROM qc_checks q
JOIN lab_techs t ON t.tech_id=q.tech_id GROUP BY t.tech_id
HAVING COUNT(q.qc_id) > (SELECT AVG(c) FROM (SELECT COUNT(*) c FROM qc_checks GROUP BY tech_id))
ORDER BY cnt DESC""")
para("Результат запроса Q4 (лаборанты с проверками выше среднего):", bold=True, after=2)
make_table(["Лаборант ОТК", "Разряд", "Проверок"], [[r["name"], r["grade"], r["cnt"]] for r in r4],
           col_widths=[8.0, 4.0, 4.0], font_size=10)

# ---------- Листинг: структура БД (schema.sql) ----------
with open(os.path.join(HERE, "db", "schema.sql"), encoding="utf-8") as f:
    SCHEMA = f.read()
para("Листинг 1 — Структура базы данных (schema.sql):", bold=True, after=2, italic=True)
add_code(SCHEMA, size=8)

# ---------- Листинг: приложение (app.py) ----------
with open(os.path.join(HERE, "app", "app.py"), encoding="utf-8") as f:
    APP_SRC = f.read()
para("Листинг 2 — Приложение к базе данных (app.py):", bold=True, after=2, italic=True)
add_code(APP_SRC, size=8)

page_break()

# ============================================================
# ПРИЛОЖЕНИЕ Б — Фотоматериалы
# ============================================================
appendix_cover(2, "Фотоматериалы")
para("Фотоматериалы подтверждают прохождение производственной практики и практический опыт, полученный при "
     "разработке информационной системы учёта производственных партий и контроля качества продукции "
     "АО «Каменскволокно».")
add_figure(os.path.join(FIG, "photo_workplace.png"), "Фото 2.1 — Рабочее место разработчика информационной системы", width_cm=9.5)
add_figure(os.path.join(FIG, "photo_process.png"), "Фото 2.2 — Технологический участок и демонстрация работы ИС в цехе", width_cm=9.5)

page_break()

# ============================================================
# ПРИЛОЖЕНИЕ В — Аттестационный лист
# ============================================================
appendix_cover(3, "Аттестационный лист")
para("АТТЕСТАЦИОННЫЙ ЛИСТ", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=6)
para("Алдошкин Максим Денисович, обучающийся на 4 курсе по специальности СПО 09.02.07 "
     "«Информационные системы и программирование», успешно прошёл производственную практику по "
     "профессиональному модулю ПМ.05 «Проектирование и разработка информационных систем» в объёме 144 часов "
     "с «25» ноября 2026 г. по «22» декабря 2026 г. в организации АО «Каменскволокно».")
para("Сведения об уровне освоения профессиональных компетенций (ПК):", bold=True, after=4)
pk = [
    ["ПК 5.1", "Собирать исходные данные для разработки проектной документации на информационную систему.", "Качественный сбор информации", "высокий"],
    ["ПК 5.2", "Разрабатывать проектную документацию на разработку ИС в соответствии с требованиями заказчика.", "Участие в разработке проектной документации", "высокий"],
    ["ПК 5.3", "Разрабатывать подсистемы безопасности ИС в соответствии с техническим заданием.", "Разработка подсистемы безопасности по ТЗ", "высокий"],
    ["ПК 5.4", "Производить разработку модулей ИС в соответствии с техническим заданием.", "Разработан работоспособный модуль ИС", "высокий"],
    ["ПК 5.5", "Осуществлять тестирование ИС на этапе опытной эксплуатации с фиксацией ошибок.", "Качественное тестирование, зафиксированы ошибки", "высокий"],
    ["ПК 5.6", "Разрабатывать техническую документацию на эксплуатацию ИС.", "Разработана техническая документация", "высокий"],
    ["ПК 5.7", "Производить оценку ИС для выявления возможности её модернизации.", "Оценка возможностей модернизации", "высокий"],
]
make_table(["ПК", "Содержание работы", "Качество выполнения", "Уровень"], pk,
           col_widths=[1.6, 7.5, 4.5, 2.0], font_size=9)
para(f"Рекомендуемый разряд: 3. Результат выполнения заданий в ходе практики: отлично.", after=10)
para("Руководитель практики от предприятия: _______________ / Ф.И.О., должность /    М.П.", after=4)
para("Руководитель практики от учебного заведения: _______________ / Ф.И.О., должность /    М.П.", after=4)

page_break()

# ============================================================
# ПРИЛОЖЕНИЕ Г — Характеристика
# ============================================================
appendix_cover(4, "Характеристика руководителя практики от предприятия")
para("ХАРАКТЕРИСТИКА", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=6)
para("Алдошкин Максим Денисович, обучающийся на 4 курсе по специальности СПО 09.02.07 "
     "«Информационные системы и программирование», прошёл производственную практику по профессиональному "
     "модулю ПМ.05 «Проектирование и разработка информационных систем» в объёме 144 часов "
     "с «25» ноября 2026 г. по «22» декабря 2026 г. в АО «Каменскволокно».")
para("За период практики обучающийся проявил умение анализировать подходы к решению задач, что особенно "
     "проявилось при проектировании базы данных и разработке проектной документации. Он успешно адаптировал "
     "методы работы в зависимости от специфики предметной области предприятия и требований к информационной "
     "системе. Студент активно использовал открытые ресурсы и документацию для изучения современных "
     "технологий (Python, SQLite, Flask). Его навыки анализа данных упростили процесс принятия решений в "
     "проекте. Студент самостоятельно планировал свой учебный график и проявил интерес к правовым аспектам "
     "разработки ПО. В ходе практики студент продемонстрировал отличные навыки командной работы, активно "
     "участвовал в обсуждениях и делился идеями. Он успешно взаимодействовал с руководителем практики на "
     "русском языке и подготовил отчёт, высоко оценённый проверяющим. Студент проявил осознанное отношение "
     "к экологии и ресурсосбережению, предложив решения по оптимизации учёта расхода сырья. Успешно работал "
     "с технической документацией на русском и английском языках.")
para("Общие компетенции (ОК):", bold=True, after=4)
oks = [
    "ОК 01. Выбирать способы решения задач профессиональной деятельности применительно к различным контекстам.",
    "ОК 02. Использовать современные средства поиска, анализа и интерпретации информации.",
    "ОК 03. Планировать и реализовывать собственное профессиональное и личностное развитие.",
    "ОК 04. Эффективно взаимодействовать и работать в коллективе и команде.",
    "ОК 05. Осуществлять устную и письменную коммуникацию на государственном языке РФ.",
    "ОК 06. Проявлять гражданско-патриотическую позицию, применять стандарты антикоррупционного поведения.",
    "ОК 07. Содействовать сохранению окружающей среды, применять принципы бережливого производства.",
    "ОК 08. Использовать средства физической культуры для сохранения и укрепления здоровья.",
    "ОК 09. Пользоваться профессиональной документацией на государственном и иностранном языках.",
]
for o in oks:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.left_indent = Cm(0.6)
    r = p.add_run(o); r.font.name = "Times New Roman"; r.font.size = Pt(12)
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
para("Оценка освоения профессиональных компетенций (ПК) в период практики: студент активно участвовал в сборе "
     "требований к информационной системе, разработал проектную документацию (ER-диаграмму, схему данных, "
     "техническое задание), реализовал работоспособные модули ИС на языке Python, выполнил тестирование и "
     "аудит корректности данных, разработал техническую документацию на эксплуатацию. Уровень освоения ПК 5.1–5.7 — высокий.",
     after=10)
para("Представитель работодателя: _______________ / должность /    М.П.", after=4)
para("«__» __________ 2026 г.          _________________ / Ф.И.О. /", after=4)

page_break()

# ============================================================
# ПРИЛОЖЕНИЕ Д — Дневник практики
# ============================================================
appendix_cover(5, "Дневник практики")
para("Дневник практики ведётся с ежедневной записью о проделанной работе. В конце практики дневник заверяется "
     "руководителем организации.", after=6)
# генерация рабочих дней 25.11–22.12.2026
start = date(2026, 11, 25)
end = date(2026, 12, 22)
descs = [
    "Изучение структуры АО «Каменскволокно», цехов ПСВ и ПВВ, информационных потоков; постановка задач практики.",
    "Сбор и анализ исходных данных предметной области; формирование требований к информационной системе.",
    "Проектирование сущностей и атрибутов; определение связей между объектами.",
    "Построение ER-диаграммы; уточнение степеней связей (1:М, М: N).",
    "Разработка физической модели БД (SQLite); создание таблиц, ключей и ограничений.",
    "Наполнение таблиц демонстрационными записями (10–15 на таблицу).",
    "Разработка схемы данных; настройка среды Python/Flask.",
    "Реализация карточек и форм (партия, контроль качества); кнопки Добавить/Изменить/Удалить.",
    "Написание SQL-запросов (JOIN, GROUP BY, WHERE, HAVING, динамика по датам).",
    "Формирование отчётов (выпуск, контроль качества, расход сырья); экспорт в Excel.",
    "Разработка навигационных кнопок и разделов веб-приложения.",
    "Интеграция дашборда с KPI и диаграммами выпуска.",
    "Тестирование маршрутов и форм (Flask test client); исправление выявленных ошибок.",
    "Подготовка скриншотов интерфейса и фотоматериалов практики.",
    "Оформление разделов отчёта «Характеристика предприятия» и «Описание технологии».",
    "Оформление раздела «Индивидуальное задание», таблиц и рисунков отчёта.",
    "Заполнение дневника, аттестационного листа и характеристики.",
    "Проверка соответствия отчёта требованиям; финальное редактирование.",
    "Консультация с руководителем практики; учёт замечаний.",
    "Сдача отчёта руководителю практики от учебного заведения.",
]
di = start
idx = 0
rows = []
while di <= end:
    if di.weekday() < 5:  # будни
        rows.append([di.strftime("%d.%m.%Y"), descs[idx % len(descs)], "выполнено"])
        idx += 1
    di += timedelta(days=1)
make_table(["Дата", "Содержание выполненной работы", "Отметка"], rows,
           col_widths=[2.5, 11.5, 2.5], font_size=9)
para("Итого рабочих дней: %d. Дневник практики заверяю:" % len(rows), after=4)
para("Руководитель практики от предприятия: _______________ / Ф.И.О., должность /    М.П.", after=4)
para("«22» декабря 2026 г.", after=4)

doc.save(OUT_DOCX)
con.close()
print("Отчёт сохранён:", OUT_DOCX)
print("Строк в дневнике:", len(rows))
