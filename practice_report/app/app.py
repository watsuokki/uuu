# -*- coding: utf-8 -*-
"""
Информационная система учёта производственных партий и контроля качества
продукции АО «Каменскволокно».

Реализована на Python 3 + Flask + SQLite (стандартная библиотека sqlite3).
Интерфейс — HTML/CSS с навигационными кнопками между разделами и формами.
Демонстрационные данные не являются реальными данными предприятия.

Запуск:
    pip install flask
    python3 app.py
    http://127.0.0.1:5000
"""
import os
import sqlite3
from flask import Flask, render_template_string, request, redirect, url_for, g

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "..", "db", "kamenskvolokno.sqlite")

app = Flask(__name__)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ---------- Макет страницы (навигационные кнопки) ----------
LAYOUT = """
<!doctype html><html lang="ru"><head><meta charset="utf-8">
<title>{{ title }}</title>
<style>
 body{font-family:'Times New Roman',serif;margin:0;background:#eef2f6;color:#1a1a1a}
 header{background:#2c6fbb;color:#fff;padding:14px 20px;font-size:18px;font-weight:bold}
 nav{background:#dbe7f6;padding:8px 12px}
 nav a{display:inline-block;margin:2px 4px;padding:7px 14px;background:#fff;border:1px solid #2c6fbb;
      border-radius:7px;color:#1a4f8a;text-decoration:none;font-size:14px}
 nav a:hover{background:#2c6fbb;color:#fff}
 main{padding:18px 22px}
 table{border-collapse:collapse;width:100%;background:#fff;margin-top:10px}
 th,td{border:1px solid #cfd8e3;padding:6px 8px;font-size:13px;text-align:left}
 th{background:#2c6fbb;color:#fff}
 tr:nth-child(even){background:#f3f7fc}
 .card{display:inline-block;width:200px;margin:8px;padding:14px;background:#fff;border:1px solid #cfd8e3;border-radius:10px;text-align:center}
 .card b{font-size:22px;color:#2c6fbb;display:block;margin-top:6px}
 .btn{padding:8px 14px;margin:3px;border:none;border-radius:7px;color:#fff;font-size:14px;cursor:pointer}
 .b-add{background:#2c6fbb}.b-ok{background:#3a8f4f}.b-del{background:#b03a2e}.b-cancel{background:#7f8c8d}
 input,select{padding:6px;margin:4px 0;width:280px;border:1px solid #9fb3c8;border-radius:5px;font-size:14px}
 label{display:block;font-size:13px;margin-top:8px}
 h2{color:#1a4f8a}
</style></head>
<body>
<header>АО «Каменскволокно» · Учёт производства и качества продукции</header>
<nav>
 <a href="/">Главная</a>
 <a href="/products">Продукция</a>
 <a href="/batches">Партии</a>
 <a href="/qc">Контроль КК</a>
 <a href="/raw">Сырьё</a>
 <a href="/sql">SQL-аналитика</a>
 <a href="/reports">Отчёты</a>
 <a href="/photos">Мои фото</a>
</nav>
<main>{{ body }}</main>
</body></html>
"""


def page(title, body):
    return render_template_string(LAYOUT, title=title, body=body)


# ---------- Главная / дашборд ----------
@app.route("/")
def index():
    db = get_db()
    batches = db.execute("SELECT COUNT(*) c FROM batches").fetchone()["c"]
    out = db.execute("SELECT ROUND(SUM(quantity),1) v FROM batches").fetchone()["v"]
    qc = db.execute("SELECT COUNT(*) c FROM qc_checks").fetchone()["c"]
    good = db.execute("SELECT COUNT(*) c FROM qc_checks WHERE result='годно'").fetchone()["c"]
    bad = db.execute("SELECT COUNT(*) c FROM qc_checks WHERE result='брак'").fetchone()["c"]
    rows = db.execute("""SELECT p.name, ROUND(SUM(b.quantity),1) v
        FROM batches b JOIN products p ON p.product_id=b.product_id
        GROUP BY p.product_id ORDER BY v DESC""").fetchall()
    bars = "".join(
        f"<div class='card' style='width:150px'><span>{r['name'][:14]}</span><b>{r['v']}</b><span>кг</span></div>"
        for r in rows)
    body = f"""
    <h2>Главная панель</h2>
    <div class='card'><span>Партий выпущено</span><b>{batches}</b></div>
    <div class='card'><span>Объём выпуска</span><b>{out}</b><span>кг</span></div>
    <div class='card'><span>Проверок КК</span><b>{qc}</b></div>
    <div class='card'><span>Годно / Брак</span><b>{good} / {bad}</b></div>
    <h2>Объём выпуска по видам продукции</h2>
    <div>{bars}</div>
    """
    return page("Главная", body)


# ---------- Справочники ----------
@app.route("/products")
def products():
    db = get_db()
    rows = db.execute("SELECT * FROM products ORDER BY product_id").fetchall()
    t = "".join(f"<tr><td>{r['product_id']}</td><td>{r['name']}</td><td>{r['pgroup']}</td>"
                f"<td>{r['standard']}</td><td>{r['unit']}</td></tr>" for r in rows)
    body = f"<h2>Виды продукции</h2><table><tr><th>№</th><th>Наименование</th><th>Группа</th><th>Стандарт</th><th>Ед.</th></tr>{t}</table>"
    return page("Продукция", body)


@app.route("/raw")
def raw():
    db = get_db()
    rows = db.execute("""SELECT m.material_id, m.name, m.mtype, m.unit, s.name supplier, m.min_stock
        FROM raw_materials m LEFT JOIN suppliers s ON s.supplier_id=m.supplier_id ORDER BY m.material_id""").fetchall()
    t = "".join(f"<tr><td>{r['material_id']}</td><td>{r['name']}</td><td>{r['mtype']}</td>"
                f"<td>{r['unit']}</td><td>{r['supplier']}</td><td>{r['min_stock']}</td></tr>" for r in rows)
    body = f"<h2>Сырьё и материалы</h2><table><tr><th>№</th><th>Наименование</th><th>Тип</th><th>Ед.</th><th>Поставщик</th><th>Мин. остаток</th></tr>{t}</table>"
    return page("Сырьё", body)


# ---------- Партии: журнал + форма ----------
@app.route("/batches")
def batches():
    db = get_db()
    rows = db.execute("""SELECT b.batch_id, p.name product, l.name line, b.bdate, b.quantity, b.unit, b.shift, b.status
        FROM batches b JOIN products p ON p.product_id=b.product_id
        JOIN lines l ON l.line_id=b.line_id ORDER BY b.batch_id""").fetchall()
    t = "".join(f"<tr><td>{r['batch_id']}</td><td>{r['product']}</td><td>{r['line']}</td>"
                f"<td>{r['bdate']}</td><td>{r['quantity']}</td><td>{r['unit']}</td>"
                f"<td>{r['shift']}</td><td>{r['status']}</td></tr>" for r in rows)
    body = f"""
    <h2>Журнал производственных партий</h2>
    <a class='btn b-add' href='/batch_new'>Добавить партию</a>
    <table><tr><th>№</th><th>Продукция</th><th>Линия</th><th>Дата</th><th>Объём</th><th>Ед.</th><th>Смена</th><th>Статус</th></tr>{t}</table>
    """
    return page("Партии", body)


@app.route("/batch_new", methods=["GET", "POST"])
def batch_new():
    db = get_db()
    if request.method == "POST":
        db.execute("INSERT INTO batches (product_id,line_id,bdate,quantity,unit,shift,status) VALUES (?,?,?,?,?,?,?)",
                   (request.form["product_id"], request.form["line_id"], request.form["bdate"],
                    request.form["quantity"], request.form["unit"], request.form["shift"], "принята"))
        db.commit()
        return redirect(url_for("batches"))
    prods = db.execute("SELECT product_id,name FROM products").fetchall()
    lines = db.execute("SELECT line_id,name FROM lines").fetchall()
    po = "".join(f"<option value='{p['product_id']}'>{p['name']}</option>" for p in prods)
    lo = "".join(f"<option value='{l['line_id']}'>{l['name']}</option>" for l in lines)
    body = f"""
    <h2>Карточка партии — новая запись</h2>
    <form method='post'>
      <label>Вид продукции</label><select name='product_id'>{po}</select>
      <label>Линия</label><select name='line_id'>{lo}</select>
      <label>Дата выпуска</label><input name='bdate' value='2026-12-15'>
      <label>Объём</label><input name='quantity' value='100'>
      <label>Ед. изм.</label><input name='unit' value='кг'>
      <label>Смена</label><input name='shift' value='1'>
      <div><button class='btn b-ok' type='submit'>Сохранить</button>
      <a class='btn b-cancel' href='/batches'>Отмена</a></div>
    </form>"""
    return page("Новая партия", body)


@app.route("/batch_del/<int:bid>")
def batch_del(bid):
    db = get_db()
    db.execute("DELETE FROM batches WHERE batch_id=?", (bid,))
    db.commit()
    return redirect(url_for("batches"))


# ---------- Контроль качества ----------
@app.route("/qc")
def qc():
    db = get_db()
    rows = db.execute("""SELECT q.qc_id, b.batch_id, p.name product, t.name tech, q.qc_date,
        q.linear_density, q.tenacity, q.elongation, q.result
        FROM qc_checks q JOIN batches b ON b.batch_id=q.batch_id
        JOIN products p ON p.product_id=b.product_id JOIN lab_techs t ON t.tech_id=q.tech_id
        ORDER BY q.qc_id""").fetchall()
    t = "".join(f"<tr><td>{r['qc_id']}</td><td>{r['batch_id']}</td><td>{r['product']}</td>"
                f"<td>{r['tech']}</td><td>{r['qc_date']}</td><td>{r['linear_density']}</td>"
                f"<td>{r['tenacity']}</td><td>{r['elongation']}</td><td>{r['result']}</td></tr>" for r in rows)
    body = f"""<h2>Журнал контроля качества (ОТК)</h2>
    <table><tr><th>№</th><th>Партия</th><th>Продукция</th><th>Лаборант</th><th>Дата</th>
    <th>Лин. плотн., текс</th><th>Разрывн. нагр., сН/текс</th><th>Удлин., %</th><th>Результат</th></tr>{t}</table>"""
    return page("Контроль КК", body)


# ---------- SQL-аналитика ----------
QUERIES = {
    "q1": ("Партии + продукция + линия + расход сырья (JOIN)", """
        SELECT b.batch_id, p.name, l.name, b.bdate, b.quantity,
               ROUND(SUM(bm.qty),1) raw_kg
        FROM batches b JOIN products p ON p.product_id=b.product_id
        JOIN lines l ON l.line_id=b.line_id
        JOIN batch_materials bm ON bm.batch_id=b.batch_id
        GROUP BY b.batch_id ORDER BY b.batch_id"""),
    "q2": ("Выпуск по видам продукции (GROUP BY)", """
        SELECT p.name, COUNT(b.batch_id) n, ROUND(SUM(b.quantity),1) vol
        FROM batches b JOIN products p ON p.product_id=b.product_id
        GROUP BY p.product_id ORDER BY vol DESC"""),
    "q3": ("Арамидные партии, прошедшие контроль (WHERE)", """
        SELECT b.batch_id, p.name, b.bdate, b.quantity, q.result
        FROM batches b JOIN products p ON p.product_id=b.product_id
        JOIN qc_checks q ON q.batch_id=b.batch_id
        WHERE p.pgroup='арамидная' AND q.result='годно' ORDER BY b.batch_id"""),
    "q4": ("Лаборанты с проверками выше среднего (HAVING)", """
        SELECT t.name, t.grade, COUNT(q.qc_id) cnt
        FROM qc_checks q JOIN lab_techs t ON t.tech_id=q.tech_id
        GROUP BY t.tech_id HAVING COUNT(q.qc_id) >
            (SELECT AVG(c) FROM (SELECT COUNT(*) c FROM qc_checks GROUP BY tech_id))
        ORDER BY cnt DESC"""),
    "q5": ("Динамика выпуска по дням", """
        SELECT b.bdate, COUNT(b.batch_id) n, ROUND(SUM(b.quantity),1) vol
        FROM batches b GROUP BY b.bdate ORDER BY b.bdate"""),
}


@app.route("/sql", methods=["GET", "POST"])
def sql():
    db = get_db()
    sel = request.form.get("q", "q2")
    title, text = QUERIES[sel]
    cur = db.execute(text)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    th = "".join(f"<th>{c}</th>" for c in cols)
    tr = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>" for r in rows)
    opts = "".join(f"<option value='{k}' {'selected' if k==sel else ''}>{v[0]}</option>" for k, v in QUERIES.items())
    body = f"""
    <h2>SQL-аналитика</h2>
    <form method='post'>
      <select name='q'>{opts}</select>
      <button class='btn b-add' type='submit'>Выполнить запрос</button>
    </form>
    <p><i>{title}</i></p>
    <pre style='background:#1e1e2e;color:#cde3ff;padding:10px;border-radius:6px'>{text.strip()}</pre>
    <table><tr>{th}</tr>{tr}</table>"""
    return page("SQL-аналитика", body)


# ---------- Отчёты ----------
@app.route("/reports")
def reports():
    db = get_db()
    r1 = db.execute("""SELECT p.name, COUNT(b.batch_id) n, ROUND(SUM(b.quantity),1) vol, b.unit
        FROM batches b JOIN products p ON p.product_id=b.product_id GROUP BY p.product_id ORDER BY vol DESC""").fetchall()
    r2 = db.execute("""SELECT p.name, q.result, COUNT(*) c FROM qc_checks q
        JOIN batches b ON b.batch_id=q.batch_id JOIN products p ON p.product_id=b.product_id
        GROUP BY p.product_id, q.result ORDER BY p.name""").fetchall()
    r3 = db.execute("""SELECT m.name, m.mtype, ROUND(SUM(bm.qty),1) used, m.min_stock,
        CASE WHEN SUM(bm.qty)>m.min_stock THEN 'норма' ELSE 'заказать' END status
        FROM batch_materials bm JOIN raw_materials m ON m.material_id=bm.material_id
        GROUP BY m.material_id ORDER BY used DESC""").fetchall()
    t1 = "".join(f"<tr><td>{r['name']}</td><td>{r['n']}</td><td>{r['vol']}</td><td>{r['unit']}</td></tr>" for r in r1)
    t2 = "".join(f"<tr><td>{r['name']}</td><td>{r['result']}</td><td>{r['c']}</td></tr>" for r in r2)
    t3 = "".join(f"<tr><td>{r['name']}</td><td>{r['mtype']}</td><td>{r['used']}</td><td>{r['min_stock']}</td><td>{r['status']}</td></tr>" for r in r3)
    body = f"""
    <h2>Отчёт 1. Выпуск продукции по видам</h2>
    <table><tr><th>Продукция</th><th>Партий</th><th>Объём</th><th>Ед.</th></tr>{t1}</table>
    <h2>Отчёт 2. Сводка контроля качества</h2>
    <table><tr><th>Продукция</th><th>Результат КК</th><th>Кол-во проверок</th></tr>{t2}</table>
    <h2>Отчёт 3. Расход сырья по партиям</h2>
    <table><tr><th>Сырьё</th><th>Тип</th><th>Израсходовано</th><th>Мин. остаток</th><th>Статус</th></tr>{t3}</table>
    """
    return page("Отчёты", body)


# ---------- Мои фото ----------
@app.route("/photos")
def photos():
    body = """
    <h2>Мои фото</h2>
    <p>Фотоматериалы, подтверждающие прохождение производственной практики
       и разработку информационной системы (см. Приложение Б к отчёту).</p>
    <div class='card'><span>Рабочее место разработчика</span></div>
    <div class='card'><span>Технологический участок цеха</span></div>
    """
    return page("Мои фото", body)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
