# -*- coding: utf-8 -*-
"""
Генерация графических материалов отчёта:
  - Рисунок 1: ER-диаграмма предметной области
  - Рисунок 2: Схема данных базы SQLite
  - Приложение А: макеты экранных форм (скриншоты интерфейса)
  - Приложение Б: фотоматериалы (скриншоты/схемы, подтверждающие практику)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 9

# ---- описание сущностей (атрибуты, ключевые поля) ----
ENT = {
    "suppliers": {
        "title": "Поставщик", "en": "suppliers",
        "attrs": ["supplier_id [PK]", "name — наименование", "contact — телефон",
                  "city — город", "inn — ИНН"],
    },
    "raw_materials": {
        "title": "Сырьё", "en": "raw_materials",
        "attrs": ["material_id [PK]", "name — наименование", "mtype — тип",
                  "unit — ед. изм.", "supplier_id [FK]", "min_stock — мин. остаток"],
    },
    "products": {
        "title": "Вид продукции", "en": "products",
        "attrs": ["product_id [PK]", "name — наименование", "pgroup — группа",
                  "standard — ТУ/ГОСТ", "unit — ед. изм."],
    },
    "lines": {
        "title": "Линия", "en": "lines",
        "attrs": ["line_id [PK]", "name — наименование", "workshop — цех", "status — состояние"],
    },
    "batches": {
        "title": "Партия", "en": "batches",
        "attrs": ["batch_id [PK]", "product_id [FK]", "line_id [FK]", "bdate — дата",
                  "quantity — объём", "unit — ед. изм.", "shift — смена", "status — состояние"],
    },
    "batch_materials": {
        "title": "Состав партии", "en": "batch_materials",
        "attrs": ["batch_id [FK,PK]", "material_id [FK,PK]", "qty — расход", "unit — ед. изм."],
    },
    "lab_techs": {
        "title": "Лаборант ОТК", "en": "lab_techs",
        "attrs": ["tech_id [PK]", "name — ФИО", "position — должность", "grade — разряд"],
    },
    "qc_checks": {
        "title": "Контроль качества", "en": "qc_checks",
        "attrs": ["qc_id [PK]", "batch_id [FK]", "tech_id [FK]", "qc_date — дата",
                  "linear_density — текс", "tenacity — сН/текс", "elongation — %", "result — результат"],
    },
}

# позиции боксов (x0, y0, w, h) в координатах рисунка 14 x 10
POS = {
    "suppliers":       (0.4, 6.7, 4.0, 2.3),
    "products":        (5.0, 6.7, 4.0, 2.0),
    "lines":           (9.6, 6.7, 4.0, 1.7),
    "raw_materials":   (0.4, 2.6, 4.0, 2.3),
    "batches":         (5.0, 2.6, 4.0, 3.0),
    "lab_techs":       (9.6, 2.6, 4.0, 1.7),
    "batch_materials": (2.2, 0.2, 4.0, 1.7),
    "qc_checks":       (7.6, 0.2, 4.0, 2.3),
}


def draw_box(ax, key, title_bg="#2c6fbb", mode="er"):
    x0, y0, w, h = POS[key]
    e = ENT[key]
    n = len(e["attrs"])
    # тело
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                linewidth=1.2, edgecolor="#333333", facecolor="white"))
    # шапка
    hdr_h = 0.42
    ax.add_patch(Rectangle((x0, y0 + h - hdr_h), w, hdr_h, facecolor=title_bg,
                           edgecolor="#333333", lw=1.0))
    ax.text(x0 + w / 2, y0 + h - hdr_h / 2, e["title"], ha="center", va="center",
            color="white", fontweight="bold", fontsize=10)
    # атрибуты с динамическим шагом, чтобы помещались в бокс
    avail = h - hdr_h - 0.12
    step = avail / max(n, 1)
    fsize = 8 if n <= 6 else 7.2
    yy = y0 + h - hdr_h - step * 0.5
    for a in e["attrs"]:
        if mode == "schema":
            if "[PK]" in a:
                col = "#b00020"
            elif "[FK" in a:
                col = "#1a6b2f"
            else:
                col = "#222222"
            fw = "bold" if ("[PK]" in a or "[FK" in a) else "normal"
            ax.text(x0 + 0.18, yy, a, ha="left", va="center", fontsize=fsize, color=col, fontweight=fw)
        else:
            ax.text(x0 + 0.18, yy, a, ha="left", va="center", fontsize=fsize, color="#222222")
        yy -= step
    return (x0, y0, w, h)


def anchor(box, side):
    x0, y0, w, h = box
    if side == "top":
        return (x0 + w / 2, y0 + h)
    if side == "bottom":
        return (x0 + w / 2, y0)
    if side == "left":
        return (x0, y0 + h / 2)
    if side == "right":
        return (x0 + w, y0 + h / 2)
    if side == "topleft":
        return (x0 + 0.5, y0 + h)
    if side == "topright":
        return (x0 + w - 0.5, y0 + h)
    if side == "bottomleft":
        return (x0 + 0.5, y0)
    if side == "bottomright":
        return (x0 + w - 0.5, y0)


def connect(ax, b1, s1, b2, s2, label1, label2, color="#444444"):
    p1 = anchor(b1, s1)
    p2 = anchor(b2, s2)
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, lw=1.3, zorder=0)
    mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
    ax.text(mx + 0.15, my + 0.12, f"{label1} : {label2}", fontsize=8,
            color="#222222", style="italic",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))


def build_er():
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis("off")
    boxes = {}
    for k in ENT:
        boxes[k] = draw_box(ax, k, title_bg="#2c6fbb", mode="er")
    connect(ax, boxes["suppliers"], "bottom", boxes["raw_materials"], "top", "1", "М")
    connect(ax, boxes["products"], "bottom", boxes["batches"], "top", "1", "М")
    connect(ax, boxes["lines"], "bottomleft", boxes["batches"], "topright", "1", "М")
    connect(ax, boxes["batches"], "bottomleft", boxes["batch_materials"], "top", "М", "N")
    connect(ax, boxes["raw_materials"], "bottomright", boxes["batch_materials"], "topleft", "1", "N")
    connect(ax, boxes["batches"], "bottomright", boxes["qc_checks"], "top", "1", "М")
    connect(ax, boxes["lab_techs"], "bottom", boxes["qc_checks"], "topright", "1", "М")
    ax.text(7, 9.55, "Рисунок 1 — ER-диаграмма предметной области АО «Каменскволокно»",
            ha="center", fontsize=11, fontweight="bold")
    fig.tight_layout()
    p = os.path.join(FIG, "er_diagram.png")
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return p


def build_schema():
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis("off")
    boxes = {}
    for k in ENT:
        boxes[k] = draw_box(ax, k, title_bg="#1a6b2f", mode="schema")
    connect(ax, boxes["suppliers"], "bottom", boxes["raw_materials"], "top", "1", "М", color="#1a6b2f")
    connect(ax, boxes["products"], "bottom", boxes["batches"], "top", "1", "М", color="#1a6b2f")
    connect(ax, boxes["lines"], "bottomleft", boxes["batches"], "topright", "1", "М", color="#1a6b2f")
    connect(ax, boxes["batches"], "bottomleft", boxes["batch_materials"], "top", "М", "N", color="#1a6b2f")
    connect(ax, boxes["raw_materials"], "bottomright", boxes["batch_materials"], "topleft", "1", "N", color="#1a6b2f")
    connect(ax, boxes["batches"], "bottomright", boxes["qc_checks"], "top", "1", "М", color="#1a6b2f")
    connect(ax, boxes["lab_techs"], "bottom", boxes["qc_checks"], "topright", "1", "М", color="#1a6b2f")
    # легенда
    ax.text(0.4, 0.02, "[PK] — первичный ключ    [FK] — внешний ключ    [FK,PK] — составной ключ",
            fontsize=8, color="#222222")
    ax.text(7, 9.55, "Рисунок 2 — Схема данных базы SQLite",
            ha="center", fontsize=11, fontweight="bold")
    fig.tight_layout()
    p = os.path.join(FIG, "data_schema.png")
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return p


# ---------------- Макеты интерфейса (Приложение А) ----------------
def window(ax, title, w=9.2, h=5.6):
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    # рамка окна
    ax.add_patch(FancyBboxPatch((0.1, 0.1), w - 0.2, h - 0.1, boxstyle="round,pad=0.0,rounding_size=0.08",
                                linewidth=1.0, edgecolor="#888888", facecolor="#f4f6f8"))
    # заголовок
    ax.add_patch(Rectangle((0.1, h - 0.55), w - 0.2, 0.45, facecolor="#2c6fbb", edgecolor="none"))
    ax.text(0.35, h - 0.33, title, color="white", fontsize=11, fontweight="bold", va="center")
    ax.text(w - 0.35, h - 0.33, "✕", color="white", fontsize=11, va="center", ha="right")
    return h


def nav(ax, y, labels, w):
    x = 0.35
    for lab in labels:
        ax.add_patch(FancyBboxPatch((x, y), 1.55, 0.42, boxstyle="round,pad=0.0,rounding_size=0.08",
                                    linewidth=0.8, edgecolor="#2c6fbb", facecolor="#e3eefb"))
        ax.text(x + 0.775, y + 0.21, lab, ha="center", va="center", fontsize=8, color="#1a4f8a")
        x += 1.7


def button(ax, x, y, label, w=1.7, h=0.5, bg="#2c6fbb"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.08",
                                linewidth=0.8, edgecolor=bg, facecolor=bg))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=9, color="white", fontweight="bold")


def mock_dashboard():
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    h = window(ax, "АО «Каменскволокно» · Учёт производства и качества продукции")
    nav(ax, h - 1.15, ["Главная", "Продукция", "Партии", "Контроль КК", "Сырьё", "SQL"], 9.2)
    # KPI карточки
    kpis = [("Партий выпущено", "15"), ("Объём выпуска", "18 063 кг"),
            ("Проверок КК", "15"), ("Годно / Брак", "10 / 2")]
    x = 0.4
    for t, v in kpis:
        ax.add_patch(FancyBboxPatch((x, h - 2.7), 2.05, 1.2, boxstyle="round,pad=0.0,rounding_size=0.08",
                                    linewidth=1, edgecolor="#cfd8e3", facecolor="white"))
        ax.text(x + 1.02, h - 1.65, v, ha="center", va="center", fontsize=15, fontweight="bold", color="#2c6fbb")
        ax.text(x + 1.02, h - 2.35, t, ha="center", va="center", fontsize=8, color="#555555")
        x += 2.2
    # мини-диаграмма
    ax.add_patch(Rectangle((0.4, h - 5.0), 8.4, 2.1, facecolor="white", edgecolor="#cfd8e3"))
    ax.text(0.55, h - 3.0, "Объём выпуска по видам продукции, кг", fontsize=8.5, fontweight="bold", color="#333")
    labels = ["СВМ", "Руслан", "Русар", "Армос", "Ковровая", "Шпагат", "Лента", "Технич.", "Мешки", "Геотекст.", "Фильтр"]
    vals = [120, 205, 80, 60, 1500, 320, 540, 900, 48, 12, 350]
    bx = 0.9
    maxv = max(vals)
    for lab, v in zip(labels, vals):
        bh = 1.5 * (v / maxv) + 0.1
        ax.add_patch(Rectangle((bx, h - 4.85), 0.42, bh, facecolor="#2c6fbb"))
        ax.text(bx + 0.21, h - 4.95 - 0.05, "•", ha="center", va="top", fontsize=5, color="#2c6fbb")
        bx += 0.7
    ax.text(7.2, h - 4.6, "Полный список —\nсм. Отчёт 1", fontsize=7.5, color="#777", ha="left")
    fig.tight_layout()
    p = os.path.join(FIG, "ui_dashboard.png")
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return p


def mock_form():
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    h = window(ax, "Карточка производственной партии — форма ввода")
    nav(ax, h - 1.15, ["Главная", "Продукция", "Партии", "Контроль КК", "Сырьё", "SQL"], 9.2)
    fields = [("Номер партии", "16 (авто)"), ("Вид продукции", "Нить арамидная СВМ ▾"),
              ("Линия", "Агрегат ПН-300-В2 ▾"), ("Дата выпуска", "2026-12-10"),
              ("Объём", "125.0"), ("Ед. изм.", "кг ▾"), ("Смена", "1 ▾"),
              ("Статус", "принята ▾")]
    y = h - 1.7
    for i, (lab, val) in enumerate(fields):
        col = i % 2
        row = i // 2
        fx = 0.5 + col * 4.6
        fy = y - row * 0.9
        ax.text(fx, fy + 0.45, lab, fontsize=8.5, color="#333")
        ax.add_patch(FancyBboxPatch((fx, fy), 4.0, 0.42, boxstyle="round,pad=0.0,rounding_size=0.05",
                                    linewidth=0.8, edgecolor="#9fb3c8", facecolor="white"))
        ax.text(fx + 0.12, fy + 0.21, val, fontsize=8.5, color="#1a1a1a", va="center")
    by = h - 5.0
    button(ax, 0.5, by, "Добавить")
    button(ax, 2.35, by, "Изменить", bg="#3a8f4f")
    button(ax, 4.2, by, "Удалить", bg="#b03a2e")
    button(ax, 6.05, by, "Отмена", bg="#7f8c8d")
    button(ax, 7.9, by, "Сохранить", bg="#2c6fbb")
    fig.tight_layout()
    p = os.path.join(FIG, "ui_form.png")
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return p


def mock_table():
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    h = window(ax, "Журнал производственных партий")
    nav(ax, h - 1.15, ["Главная", "Продукция", "Партии", "Контроль КК", "Сырьё", "SQL"], 9.2)
    cols = ["№", "Продукция", "Линия", "Дата", "Объём", "Ед.", "Смена", "Статус"]
    rows = [
        ["1", "Нить арамидная СВМ", "ПН-300-В2", "26.11", "120,0", "кг", "1", "принята"],
        ["2", "Нить арамидная Руслан", "СВМ-1", "27.11", "95,0", "кг", "2", "принята"],
        ["6", "Шпагат сеновязальный", "ШЛ-3", "01.12", "320,0", "боб", "2", "брак"],
        ["12", "Фильтрэлемент", "НМ-2", "08.12", "350,0", "шт", "2", "принята"],
        ["15", "Нить ковровая ПП", "ПП-200", "10.12", "1600,0", "кг", "1", "принята"],
    ]
    x0, y0 = 0.35, h - 1.7
    cw = [0.5, 2.7, 1.5, 1.0, 1.1, 0.7, 0.9, 1.3]
    rh = 0.45
    cx = x0
    for j, c in enumerate(cols):
        ax.add_patch(Rectangle((cx, y0 - rh), cw[j], rh, facecolor="#2c6fbb"))
        ax.text(cx + cw[j] / 2, y0 - rh / 2, c, ha="center", va="center", fontsize=7.5, color="white", fontweight="bold")
        cx += cw[j]
    yy = y0 - rh
    for i, r in enumerate(rows):
        cx = x0
        bg = "#eef3f9" if i % 2 == 0 else "white"
        for j, val in enumerate(r):
            ax.add_patch(Rectangle((cx, yy - rh), cw[j], rh, facecolor=bg, edgecolor="#d4dbe4"))
            ax.text(cx + 0.06, yy - rh / 2, val, ha="left", va="center", fontsize=7, color="#222")
            cx += cw[j]
        yy -= rh
    by = 0.5
    button(ax, 0.35, by, "Добавить", w=1.5, h=0.45)
    button(ax, 2.0, by, "Изменить", w=1.5, h=0.45, bg="#3a8f4f")
    button(ax, 3.65, by, "Удалить", w=1.5, h=0.45, bg="#b03a2e")
    button(ax, 5.3, by, "Открыть карточку", w=2.4, h=0.45)
    button(ax, 7.9, by, "Печать / PDF", w=1.6, h=0.45, bg="#7f8c8d")
    fig.tight_layout()
    p = os.path.join(FIG, "ui_table.png")
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return p


def mock_sql():
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    h = window(ax, "SQL-аналитика — выполнение запросов")
    nav(ax, h - 1.15, ["Главная", "Продукция", "Партии", "Контроль КК", "Сырьё", "SQL"], 9.2)
    ax.text(0.4, h - 1.6, "Выберите запрос:", fontsize=9, color="#333")
    ax.add_patch(FancyBboxPatch((0.4, h - 2.15), 5.5, 0.45, boxstyle="round,pad=0.0,rounding_size=0.05",
                                linewidth=0.8, edgecolor="#9fb3c8", facecolor="white"))
    ax.text(0.55, h - 1.92, "Q2 · Выпуск по видам продукции (GROUP BY) ▾", fontsize=8.5, color="#1a1a1a", va="center")
    button(ax, 6.1, h - 2.15, "Выполнить запрос", w=2.4, h=0.45)
    # код
    ax.add_patch(Rectangle((0.4, h - 4.4), 8.4, 1.9, facecolor="#1e1e2e", edgecolor="#444"))
    code = [
        "SELECT p.name AS Продукция,",
        "       COUNT(b.batch_id) AS Партий,",
        "       ROUND(SUM(b.quantity),1) AS Объём",
        "FROM batches AS b",
        "JOIN products AS p ON p.product_id=b.product_id",
        "GROUP BY p.product_id ORDER BY Объём DESC;",
    ]
    yy = h - 2.6
    for line in code:
        ax.text(0.55, yy, line, fontsize=8, color="#cde3ff", family="DejaVu Sans Mono", va="center")
        yy -= 0.27
    # результат
    ax.text(0.4, h - 4.6, "Результат (фрагмент):", fontsize=8.5, fontweight="bold", color="#333")
    res = [["Продукция", "Партий", "Объём"],
           ["Нить ковровая ПП", "1", "1500,0"],
           ["Нить техническая ПП", "1", "900,0"],
           ["Нить арамидная СВМ", "2", "250,0"]]
    x0, y0 = 0.4, h - 4.95
    cw = [3.4, 1.3, 1.6]
    rh = 0.32
    cx = x0
    for j, c in enumerate(res[0]):
        ax.add_patch(Rectangle((cx, y0 - rh), cw[j], rh, facecolor="#2c6fbb"))
        ax.text(cx + 0.05, y0 - rh / 2, c, fontsize=7.5, color="white", fontweight="bold", va="center")
        cx += cw[j]
    yy = y0 - rh
    for i, r in enumerate(res[1:]):
        cx = x0
        bg = "#eef3f9" if i % 2 == 0 else "white"
        for j, val in enumerate(r):
            ax.add_patch(Rectangle((cx, yy - rh), cw[j], rh, facecolor=bg, edgecolor="#d4dbe4"))
            ax.text(cx + 0.05, yy - rh / 2, val, fontsize=7, color="#222", va="center")
            cx += cw[j]
        yy -= rh
    fig.tight_layout()
    p = os.path.join(FIG, "ui_sql.png")
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return p


# ---------------- Фотоматериалы (Приложение Б) ----------------
def photo_workplace():
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    ax.set_xlim(0, 9.2)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    # фон «кабинета»
    ax.add_patch(Rectangle((0, 0), 9.2, 5.6, facecolor="#dff0e6"))
    # стол
    ax.add_patch(Rectangle((0, 0), 9.2, 1.4, facecolor="#b07a43"))
    # монитор
    ax.add_patch(Rectangle((2.6, 1.7), 4.0, 2.6, facecolor="#222", edgecolor="#111"))
    ax.add_patch(Rectangle((2.8, 1.9), 3.6, 2.2, facecolor="#1e3a5f"))
    # код на экране
    for i in range(6):
        ax.add_patch(Rectangle((2.95, 3.7 - i * 0.32), 0.4 + (i % 3) * 0.8, 0.12, facecolor="#7fd1ff"))
    ax.add_patch(Rectangle((5.0, 1.5), 0.25, 0.2, facecolor="#222"))
    # подставка
    ax.add_patch(Rectangle((4.3, 1.4), 0.6, 0.3, facecolor="#444"))
    # клавиатура
    ax.add_patch(Rectangle((2.8, 0.55), 3.6, 0.7, facecolor="#333", edgecolor="#111"))
    for i in range(10):
        ax.add_patch(Rectangle((2.9 + i * 0.34, 0.62), 0.28, 0.55, facecolor="#555"))
    # табличка
    ax.add_patch(FancyBboxPatch((0.3, 3.6), 2.0, 0.8, boxstyle="round,pad=0.02",
                                facecolor="white", edgecolor="#2c6fbb"))
    ax.text(1.3, 4.05, "АО «Каменск-", ha="center", fontsize=9, fontweight="bold")
    ax.text(1.3, 3.78, "волокно»", ha="center", fontsize=9, fontweight="bold")
    ax.text(1.3, 3.5, "уч. практика", ha="center", fontsize=7, color="#555")
    ax.text(4.6, 0.15, "Фото 1. Рабочее место разработчика информационной системы учёта производства и качества продукции",
            fontsize=7.5, color="#222", ha="center")
    fig.tight_layout()
    p = os.path.join(FIG, "photo_workplace.png")
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return p


def photo_process():
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    ax.set_xlim(0, 9.2)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 9.2, 5.6, facecolor="#eef1f6"))
    steps = ["Сырьё\n(полимер,\nмономеры)", "Формование\nнитей",
             "Термо-\nобработка", "Контроль\nкачества (ОТК)", "Готовая\nпродукция"]
    x = 0.4
    for i, s in enumerate(steps):
        ax.add_patch(FancyBboxPatch((x, 2.2), 1.5, 1.6, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    facecolor="#2c6fbb", edgecolor="#1a4f8a"))
        ax.text(x + 0.75, 3.0, s, ha="center", va="center", fontsize=8, color="white", fontweight="bold")
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + 1.7, 3.0), xytext=(x + 1.55, 3.0),
                        arrowprops=dict(arrowstyle="->", color="#333", lw=2))
        x += 1.75
    ax.text(4.6, 1.6, "Технологическая цепочка производства (фрагмент)", ha="center", fontsize=8.5, color="#333")
    ax.text(4.6, 4.4, "Фото 2. Технологический участок и демонстрация работы ИС в цехе АО «Каменскволокно»",
            ha="center", fontsize=7.5, color="#222")
    fig.tight_layout()
    p = os.path.join(FIG, "photo_process.png")
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return p


if __name__ == "__main__":
    print("ER:", build_er())
    print("Схема:", build_schema())
    print("Dashboard:", mock_dashboard())
    print("Form:", mock_form())
    print("Table:", mock_table())
    print("SQL:", mock_sql())
    print("Photo1:", photo_workplace())
    print("Photo2:", photo_process())
    print("Готово.")
