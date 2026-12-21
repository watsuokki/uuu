# -*- coding: utf-8 -*-
"""Какие красивые скриншоты веб-приложения (матplotlib-рендер, без браузера)."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle
from matplotlib.colors import to_rgb

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["savefig.dpi"] = 160

NAVY = "#0e2240"
NAVY2 = "#16305a"
ACCENT = "#3fbf8f"
ACCENT2 = "#4a7dff"
AMBER = "#f2a93b"
RED = "#e05858"
BG = "#f3f6fb"
LINE = "#e5e9f2"


def grad(ax, x, y, w, h, c1, c2, vertical=True):
    n = 200
    t = np.linspace(0, 1, n)
    a, b = np.array(to_rgb(c1)), np.array(to_rgb(c2))
    if vertical:
        img = np.zeros((n, 1, 3))
        for i in range(n):
            img[i, 0] = a + (b - a) * t[i]
        ax.imshow(img, extent=[x, x + w, y, y + h], aspect="auto", origin="upper", interpolation="bicubic", zorder=1)
    else:
        img = np.zeros((1, n, 3))
        for i in range(n):
            img[0, i] = a + (b - a) * t[i]
        ax.imshow(img, extent=[x, x + w, y, y + h], aspect="auto", origin="lower", interpolation="bicubic", zorder=1)


def shadow(ax, x, y, w, h, r=0.09, alpha=0.10, dx=0.05, dy=0.04):
    ax.add_patch(FancyBboxPatch((x + dx, y - dy), w, h,
                                boxstyle=f"round,pad=0,rounding_size={r}",
                                facecolor="#0b1a2e", alpha=alpha, edgecolor="none"))


def card(ax, x, y, w, h, r=0.10, fc="white", ec=None, lw=0.0, alpha=1.0, shadow_=True):
    if shadow_:
        shadow(ax, x, y, w, h, r, alpha=0.07, dx=0.06, dy=0.045)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                facecolor=fc, edgecolor=ec if ec else "none",
                                linewidth=lw, alpha=alpha))


def badge(ax, x, y, d, txt, c1=ACCENT, c2=ACCENT2, color="white"):
    ax.add_patch(Circle((x, y), d, facecolor=NAVY, edgecolor="none"))
    # gradient disc approximation: two circles
    ax.add_patch(Circle((x, y), d, facecolor=ACCENT2, edgecolor="none", alpha=0.85))
    ax.add_patch(Circle((x, y), d * 0.72, facecolor=ACCENT, edgecolor="none", alpha=0.9))
    ax.text(x, y, txt, ha="center", va="center", color=color, fontsize=8, fontweight="bold")


def sidebar(ax, w, h, active="Главная"):
    grad(ax, 0, 0, w, h, NAVY2, NAVY, vertical=True)
    # logo badge
    grad(ax, 0.30, h - 0.60, 0.58, 0.58, ACCENT, ACCENT2, vertical=True)
    ax.text(0.59, h - 0.31, "КВ", ha="center", va="center", color="white", fontsize=10.5, fontweight="bold")
    # brand name on one line (stacked below logo)
    ax.text(0.32, h - 0.86, "АО «Каменскволокно»", ha="left", va="center", color="white", fontsize=8.2, fontweight="bold")
    ax.text(0.32, h - 1.08, "Учёт производства и качества", ha="left", va="center", color="#9fb3d1", fontsize=6.3)
    ax.plot([0.28, w - 0.28], [h - 1.36, h - 1.36], color="#3b5a86", lw=1.1)
    nav = ["Главная", "Продукция", "Партии", "Контроль качества", "Сырьё", "SQL-аналитика", "Отчёты", "Мои фото"]
    y0 = h - 1.70
    for i, label in enumerate(nav):
        yy = y0 - i * 0.50
        active_here = (label == active)
        if active_here:
            ax.add_patch(FancyBboxPatch((0.18, yy - 0.19), w - 0.36, 0.38,
                                        boxstyle="round,pad=0,rounding_size=0.07",
                                        facecolor="#22395e", edgecolor="none", zorder=2))
            ax.plot([0.24], [yy], marker="o", markersize=7, color=ACCENT, markeredgecolor="none", zorder=3)
            ax.text(0.52, yy, label, ha="left", va="center", color="white", fontsize=8.6, fontweight="bold", zorder=3)
        else:
            ax.plot([0.50], [yy], marker="o", markersize=6, color="#3b5a86", markeredgecolor="none", zorder=2)
            ax.text(0.78, yy, label, ha="left", va="center", color="#c2d2ea", fontsize=8.6, zorder=3)


def title_bar(ax, x, y, w, title, subtitle=None, avatar="А", user="Алдошкин М.Д."):
    card(ax, x, y - 0.62, w, 0.62, r=0.09, fc="white")
    ax.text(x + 0.30, y - 0.20, title, ha="left", va="center", fontsize=13, fontweight="bold", color="#12233d")
    ax.text(x + 0.30, y - 0.46, subtitle or "АО «Каменскволокно» · ПСВ / ПВВ", ha="left", va="center", fontsize=6.4, color="#7d899c")
    # avatar pill: right side, inside the card
    px = x + w - 2.02
    card(ax, px, y - 0.46, 1.86, 0.34, r=0.17, fc="#f3f6fb", ec="#e5e9f2", lw=0.8, shadow_=False)
    ax.add_patch(Circle((px + 0.24, y - 0.29), 0.125, facecolor="#4a7dff", edgecolor="none"))
    ax.text(px + 0.24, y - 0.29, avatar, ha="center", va="center", color="white", fontsize=7.0, fontweight="bold")
    ax.text(px + 0.44, y - 0.29, user, ha="left", va="center", color="#12233d", fontsize=6.6, fontweight="bold")


def kpi_card(ax, x, y, w, h, label, value, unit, bar, tag):
    card(ax, x, y, w, h, r=0.11, fc="white")
    # top accent strip
    ax.add_patch(Rectangle((x + 0.24, y + h - 0.05), w - 0.48, 0.05, facecolor=bar, edgecolor="none"))
    ax.text(x + 0.24, y + h - 0.30, label.upper(), ha="left", va="center", fontsize=5.6, color="#7d899c", fontweight="bold")
    ax.text(x + 0.24, y + 0.50, value, ha="left", va="center", fontsize=16, fontweight="bold", color="#12233d")
    ax.text(x + 0.24, y + 0.22, unit, ha="left", va="center", fontsize=6.8, color="#98a4b6")


def bar_row(ax, x, y, w_total, n, name, val, maxv, grad_c=ACCENT2):
    # number circle
    ax.add_patch(Circle((x + 0.16, y), 0.11, facecolor="#eef3fb", edgecolor="#d8e2f2", lw=1))
    ax.text(x + 0.16, y, str(n), ha="center", va="center", fontsize=6.5, fontweight="bold", color="#3f6bb0")
    # product name
    ax.text(x + 0.38, y, name, ha="left", va="center", fontsize=7.6, fontweight="bold", color="#12233d")
    # bar track
    track_x = x + 2.10
    track_w = w_total - 2.10 - 1.15
    ax.add_patch(FancyBboxPatch((track_x, y - 0.085), track_w, 0.17,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                facecolor="#eef1f8", edgecolor="none"))
    # bar fill (gradient via imshow)
    bw = track_w * (val / maxv)
    if bw > 0.05:
        from matplotlib.colors import to_rgb
        arr = np.linspace(0, 1, 40).reshape(1, -1)
        a = np.array(to_rgb(ACCENT2)); b = np.array(to_rgb(ACCENT))
        img = np.zeros((1, 40, 3))
        for i in range(40):
            img[0, i] = a + (b - a) * arr[0, i]
        ax.imshow(img, extent=[track_x + 0.02, track_x + 0.02 + bw, y - 0.075, y + 0.075], origin="lower", aspect="auto", zorder=1)
    ax.text(x + w_total, y, f"{int(val):,}".replace(",", " ") + " кг", ha="right", va="center", fontsize=7.5, fontweight="bold", color="#12233d")


# ---------------- 1. Панель управления ----------------
def dashboard():
    fig, ax = plt.subplots(figsize=(9.8, 6.0))
    ax.set_xlim(0, 9.8); ax.set_ylim(0, 6.0); ax.axis("off")
    ax.set_facecolor(BG)
    sidebar(ax, 2.75, 6.0, active="Главная")
    main_x = 2.75 + 0.35
    main_w = 9.8 - main_x - 0.30
    # title bar
    title_bar(ax, main_x, 5.78, main_w, "Главная панель", "Сводные показатели за период")
    # KPI cards
    kw = (main_w - 3 * 0.22) / 4
    kpi_card(ax, main_x, 3.62, kw, 1.10, "Партий выпущено", "15", "за период", ACCENT2, "k")
    kpi_card(ax, main_x + kw + 0.22, 3.62, kw, 1.10, "Объём выпуска", "18 063", "кг / боб", ACCENT, "k")
    kpi_card(ax, main_x + (kw + 0.22) * 2, 3.62, kw, 1.10, "Проверок КК", "15", "протоколов", AMBER, "k")
    kpi_card(ax, main_x + (kw + 0.22) * 3, 3.62, kw, 1.10, "Годно / Брак", "10 / 2", "результат КК", RED, "k")
    # chart card
    chart_y = 0.40
    chart_h = 2.90
    card(ax, main_x, chart_y, main_w, chart_h, r=0.12, fc="white")
    ax.text(main_x + 0.33, chart_y + chart_h - 0.30, "Объём выпуска по видам продукции, кг",
            fontsize=11.5, fontweight="bold", color="#12233d", ha="left", va="center")
    data = [("Нить ковровая ПП", 1800), ("Нить арамидная СВМ", 250), ("Шпагат тепличный", 210),
            ("Нить техническая ПП", 900), ("Лента упаковочная", 540), ("Фильтрэлемент", 350)]
    maxv = max(v for _, v in data)
    y = chart_y + chart_h - 0.72
    for i, (name, v) in enumerate(data):
        bar_row(ax, main_x + 0.33, y, main_w - 0.66, i + 1, name, v, maxv)
        y -= 0.365
    p = os.path.join(FIG, "ui_dashboard.png")
    fig.savefig(p, bbox_inches="tight", facecolor=BG, pad_inches=0.12)
    plt.close(fig)
    return p


# ---------------- 2. Журнал партий ----------------
def table():
    fig, ax = plt.subplots(figsize=(9.8, 6.0))
    ax.set_xlim(0, 9.8); ax.set_ylim(0, 6.0); ax.axis("off")
    ax.set_facecolor(BG)
    sidebar(ax, 2.75, 6.0, active="Партии")
    main_x = 2.75 + 0.35
    main_w = 9.8 - main_x - 0.30
    title_bar(ax, main_x, 5.78, main_w, "Журнал партий", "Все выпущенные партии продукции")
    # toolbar
    ax.text(main_x, 4.88, "15 записей", fontsize=11, fontweight="bold", color="#12233d", va="center")
    card(ax, main_x + main_w - 1.90, 4.68, 1.90, 0.39, r=0.08, fc=ACCENT2, shadow_=False)
    ax.text(main_x + main_w - 0.95, 4.875, "+ Добавить партию", ha="center", va="center", fontsize=8.0, fontweight="bold", color="white")
    # columns
    cols = [("№", 0.28, 0.30), ("Продукция", 0.85, 2.40), ("Линия", 3.30, 0.90), ("Дата", 4.26, 0.55), ("Объём", 4.87, 0.62), ("Статус", 5.50, 0.85)]
    hdr_y = 4.12
    card(ax, main_x, hdr_y, main_w, 0.44, r=0.08, fc=NAVY, shadow_=False)
    for label, rel_x, rel_w in cols:
        ax.text(main_x + rel_x, hdr_y + 0.22, label, ha="left", va="center", fontsize=7.6, fontweight="bold", color="white")
    rows = [
        ("1", "Нить арамидная СВМ", "ПН-300-В2", "26.11", "120,0 кг", "принята"),
        ("2", "Нить арамидная Руслан", "СВМ-1", "27.11", "95,0 кг", "принята"),
        ("6", "Шпагат сеновязальный", "ШЛ-3", "30.11", "320,0 боб", "брак"),
        ("12", "Фильтрэлемент картриджный", "НМ-2", "08.12", "350,0 шт", "принята"),
        ("15", "Нить ковровая ПП", "ПП-200", "10.12", "1 600 кг", "принята"),
    ]
    yy = hdr_y - 0.02
    for i, (n, prod, line, date, qty, status) in enumerate(rows):
        rh = 0.40
        y0 = yy - rh
        bg = "#ffffff" if i % 2 == 0 else "#f7fafd"
        ax.add_patch(Rectangle((main_x, y0), main_w, rh, facecolor=bg, edgecolor="none", zorder=2))
        ax.text(main_x + 0.28, y0 + rh / 2, n, ha="left", va="center", fontsize=7.6, color="#12233d", fontweight="bold", zorder=3)
        ax.text(main_x + 0.85, y0 + rh / 2, prod, ha="left", va="center", fontsize=7.4, color="#12233d", zorder=3)
        ax.text(main_x + 3.30, y0 + rh / 2, line, ha="left", va="center", fontsize=7.4, color="#3d4a5e", zorder=3)
        ax.text(main_x + 4.26, y0 + rh / 2, date, ha="left", va="center", fontsize=7.4, color="#3d4a5e", zorder=3)
        ax.text(main_x + 4.87, y0 + rh / 2, qty, ha="left", va="center", fontsize=7.4, color="#12233d", fontweight="bold", zorder=3)
        sc = "#1c8a4c" if status == "принята" else "#c0392b"
        pill_bg = "#e9f7ef" if status == "принята" else "#fdecea"
        card(ax, main_x + 5.50, y0 + rh / 2 - 0.115, 0.85, 0.23, r=0.11, fc=pill_bg, shadow_=False)
        ax.text(main_x + 5.925, y0 + rh / 2, status, ha="center", va="center", fontsize=6.4, fontweight="bold", color=sc, zorder=3)
        yy = y0
    p = os.path.join(FIG, "ui_table.png")
    fig.savefig(p, bbox_inches="tight", facecolor=BG, pad_inches=0.12)
    plt.close(fig)
    return p


# ---------------- 3. SQL-аналитика ----------------
def sql():
    fig, ax = plt.subplots(figsize=(9.8, 6.0))
    ax.set_xlim(0, 9.8); ax.set_ylim(0, 6.0); ax.axis("off")
    ax.set_facecolor(BG)
    sidebar(ax, 2.75, 6.0, active="SQL-аналитика")
    main_x = 2.75 + 0.35
    main_w = 9.8 - main_x - 0.30
    title_bar(ax, main_x, 5.78, main_w, "SQL-аналитика", "Выполнение запросов к базе")
    # select row
    card(ax, main_x, 4.58, main_w, 0.50, r=0.09, fc="white")
    ax.text(main_x + 0.28, 4.83, "Выберите запрос:", fontsize=8.5, color="#3d4a5e", va="center")
    ax.add_patch(Rectangle((main_x + 1.98, 4.64), main_w - 2.20, 0.34, facecolor="#f6f8fc", edgecolor="#d8e2f2", lw=1.1))
    ax.text(main_x + 2.14, 4.81, "Q2 · Выпуск по видам продукции (GROUP BY)", ha="left", va="center",
            fontsize=8, color="#12233d", fontweight="bold")
    # code block
    card(ax, main_x, 1.72, main_w, 2.68, r=0.11, fc="#0d1526", shadow_=False)
    code = [
        ("SELECT", "p.name, p.pgroup,"),
        ("        ", "COUNT(b.batch_id) AS n,"),
        ("        ", "ROUND(SUM(b.quantity),1) AS vol,"),
        ("        ", "b.unit"),
        ("FROM", "batches AS b"),
        ("JOIN", "products AS p ON p.product_id=b.product_id"),
        ("GROUP BY", "p.product_id, p.name, p.pgroup"),
        ("ORDER BY", "vol DESC;"),
    ]
    yy = 4.07
    for kw, rest in code:
        ax.text(main_x + 0.30, yy, kw, ha="left", va="center", fontsize=8.5, color="#7ee0a3", family="DejaVu Sans Mono", fontweight="bold")
        ax.text(main_x + 1.55, yy, rest, ha="left", va="center", fontsize=8.0, color="#c3e2ff", family="DejaVu Sans Mono")
        yy -= 0.285
    # result strip
    cols = [("Продукция", 0.0, 3.0), ("Партий", 3.0, 0.9), ("Объём", 3.9, 1.1)]
    card(ax, main_x, 0.34, main_w, 1.02, r=0.09, fc=NAVY, shadow_=False)
    ax.text(main_x, 1.52, "Результат (фрагмент)", fontsize=10, fontweight="bold", color="#12233d", va="center", zorder=30)
    for label, rel_x, rel_w in cols:
        ax.text(main_x + rel_x + 0.26, 1.10, label, ha="left", va="center", fontsize=6.9, fontweight="bold", color="#7d97bd")
    rows = [("Нить ковровая ПП", "2", "2 900,0"), ("Шпагат тепличный", "1", "210,0")]
    yy = 0.82
    for prod, n, v in rows:
        ax.text(main_x + 0.26, yy, prod, ha="left", va="center", fontsize=7.4, color="white", fontweight="bold")
        ax.text(main_x + 3.26, yy, n, ha="left", va="center", fontsize=7.4, color="#c8d4e4")
        ax.text(main_x + 4.16, yy, v + " кг", ha="left", va="center", fontsize=7.4, color="#c8d4e4")
        yy -= 0.30
    p = os.path.join(FIG, "ui_sql.png")
    fig.savefig(p, bbox_inches="tight", facecolor=BG, pad_inches=0.12)
    plt.close(fig)
    return p


def form():
    fig, ax = plt.subplots(figsize=(9.8, 6.0))
    ax.set_xlim(0, 9.8); ax.set_ylim(0, 6.0); ax.axis("off")
    ax.set_facecolor(BG)
    sidebar(ax, 2.75, 6.0, active="Партии")
    main_x = 2.75 + 0.35
    main_w = 9.8 - main_x - 0.30
    title_bar(ax, main_x, 5.78, main_w, "Карточка партии", "Новое заполнение · Партия №16")
    # card with fields
    card(ax, main_x, 0.62, main_w, 4.30, r=0.13, fc="white")
    ax.text(main_x + 0.33, 4.48, "Реквизиты партии", fontsize=12, fontweight="bold", color="#12233d")
    fields = [
        ("Вид продукции", "Нить арамидная СВМ", main_x + 0.33, 3.82, 3.10),
        ("Линия", "Агрегат ПН-300-В2", main_x + 3.58, 3.82, 2.17),
        ("Дата выпуска", "2026-12-10", main_x + 0.33, 2.82, 2.20),
        ("Объём", "125,0", main_x + 2.73, 2.82, 1.25),
        ("Ед. изм.", "кг", main_x + 4.18, 2.82, 1.66),
        ("Смена", "1", main_x + 0.33, 1.95, 1.45),
        ("Статус", "принята", main_x + 1.98, 1.95, 2.15),
    ]
    for label, value, fx, fy, fw in fields:
        ax.text(fx, fy + 0.26, label.upper(), fontsize=6.4, fontweight="bold", color="#7d899c")
        ax.add_patch(Rectangle((fx, fy - 0.09), fw, 0.34, facecolor="#f6f8fc", edgecolor="#d8e2f2", lw=1.2))
        ax.text(fx + 0.10, fy + 0.08, value, fontsize=8.6, color="#12233d", va="center")
    # buttons
    by = 0.90
    btn = [("Сохранить", ACCENT, 0.0, 1.35), ("Изменить", ACCENT2, 1.45, 1.35),
           ("Удалить", RED, 2.9, 1.28), ("Отмена", "#8a97ad", 4.28, 1.2)]
    for label, c, dx, w in btn:
        card(ax, main_x + 0.33 + dx, by, w, 0.42, r=0.08, fc=c, shadow_=False)
        ax.text(main_x + 0.33 + dx + w / 2, by + 0.21, label, ha="center", va="center", fontsize=8.4, fontweight="bold", color="white")
    p = os.path.join(FIG, "ui_form.png")
    fig.savefig(p, bbox_inches="tight", facecolor=BG, pad_inches=0.12)
    plt.close(fig)
    return p


if __name__ == "__main__":
    print("dashboard:", dashboard())
    print("table:", table())
    print("sql:", sql())
    print("form:", form())
    print("Готово.")
