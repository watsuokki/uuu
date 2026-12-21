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
<title>{{ title }} — АО «Каменскволокно»</title>
<style>
:root{--navy:#0e2240;--navy2:#16305a;--accent:#3fbf8f;--accent2:#4a7dff;--red:#e05858;--text:#1c2433;--muted:#6b7789;--line:#e5e9f2;--bg:#f3f6fb}
*{box-sizing:border-box}
body{font-family:'Segoe UI',Arial,'Helvetica Neue',sans-serif;margin:0;background:var(--bg);color:var(--text)}
.app{display:flex;min-height:100vh}
.sidebar{width:240px;background:linear-gradient(180deg,var(--navy) 0%,var(--navy2) 100%);color:#fff;padding:22px 0;position:fixed;top:0;bottom:0;left:0;overflow:auto;box-shadow:2px 0 24px rgba(14,34,64,.25)}
.brand{display:flex;align-items:center;gap:10px;padding:0 18px 20px;border-bottom:1px solid rgba(255,255,255,.12)}
.logo{width:42px;height:42px;border-radius:11px;background:linear-gradient(135deg,var(--accent),var(--accent2));display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:800;color:#fff;box-shadow:0 4px 14px rgba(74,125,255,.4)}
.brand-name{font-weight:700;font-size:14px;line-height:1.25}
.brand-sub{font-size:11px;opacity:.75;font-weight:400}
nav{margin-top:16px}
nav a{display:flex;align-items:center;gap:12px;color:rgba(255,255,255,.82);text-decoration:none;padding:10px 18px;font-size:13.5px;transition:.2s;border-left:3px solid transparent}
nav a:hover{background:rgba(255,255,255,.08);color:#fff;border-left-color:var(--accent)}
nav a.active{background:rgba(255,255,255,.13);color:#fff;border-left-color:var(--accent)}
.dot{width:8px;height:8px;border-radius:50%;background:var(--accent);flex:none}
main{flex:1;margin-left:240px;padding:26px 30px 40px}
.topbar{display:flex;align-items:center;justify-content:space-between;margin-bottom:22px}
.crumb{color:var(--muted);font-size:12.5px}
.topbar h1{font-size:22px;font-weight:700;margin:0;color:#12233d;letter-spacing:-.2px}
.whoami{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid var(--line);border-radius:999px;padding:6px 14px 6px 6px;box-shadow:0 2px 10px rgba(20,40,70,.06)}
.avatar{width:30px;height:30px;border-radius:50%;background:linear-gradient(135deg,#4a7dff,#3fbf8f);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px}
.whoami span{font-size:13px;font-weight:600}
.kpi-grid{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:22px}
.kpi{flex:1 1 190px;background:#fff;border-radius:14px;padding:16px 18px;border:1px solid var(--line);box-shadow:0 3px 14px rgba(20,40,70,.06);position:relative;overflow:hidden}
.kpi::before{content:"";position:absolute;top:0;left:0;right:0;height:4px;background:var(--bar,#3a8f4f)}
.kpi.k1{--bar:#4a7dff}.kpi.k2{--bar:#3fbf8f}.kpi.k3{--bar:#f2a93b}.kpi.k4{--bar:#e05858}
.kpi .label{font-size:12.5px;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:.5px}
.kpi .value{font-size:30px;font-weight:800;color:#12233d;margin:6px 0 2px;letter-spacing:-.5px}
.kpi .unit{font-size:12px;color:var(--muted)}
.card{background:#fff;border:1px solid var(--line);border-radius:16px;box-shadow:0 3px 14px rgba(20,40,70,.06);padding:22px;margin-bottom:20px}
.card h2{margin:0 0 14px;font-size:16px;color:#12233d;font-weight:700;border-bottom:1px solid var(--line);padding-bottom:12px}
.barrow{display:flex;align-items:center;gap:12px;margin:9px 0}
.barrow .n{width:40px;text-align:right;font-size:12px;color:var(--muted);font-weight:700}
.barrow .t{flex:1;height:22px;background:#eef1f8;border-radius:6px;overflow:hidden}
.barrow .t i{display:block;height:100%;background:linear-gradient(90deg,var(--accent2),var(--accent));border-radius:6px}
.barrow .v{width:74px;font-size:12.5px;color:#12233d;font-weight:700}
table{border-collapse:separate;border-spacing:0;width:100%;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:0 3px 14px rgba(20,40,70,.05)}
th,td{padding:11px 13px;font-size:13px;text-align:left;border-bottom:1px solid var(--line)}
th{background:var(--navy);color:#fff;font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.4px}
tr:last-child td{border-bottom:none}
tr:nth-child(even) td{background:#fafbfe}
tr:hover td{background:#eef4ff}
td.good{color:#1c8a4c;font-weight:700}
td.bad{color:#c0392b;font-weight:700}
.btn{display:inline-block;padding:10px 20px;margin:3px;border:none;border-radius:10px;color:#fff;font-size:13.5px;font-weight:600;cursor:pointer;text-decoration:none;transition:.2s}
.btn:hover{transform:translateY(-1px);box-shadow:0 5px 14px rgba(20,40,70,.28)}
.b-add{background:linear-gradient(135deg,#4a7dff,#2c5fd8)}
.b-ok{background:linear-gradient(135deg,#3fbf8f,#2a9f6e)}
.b-del{background:linear-gradient(135deg,#e05858,#c0392b)}
.b-cancel{background:linear-gradient(135deg,#8a97ad,#6b7789)}
.b-back{background:#fff;color:#1a4f8a;border:1px solid #c2d2ea}
form input,form select{padding:10px 12px;margin:5px 0 10px;width:320px;border:1px solid #d4dae8;border-radius:9px;font-size:14px;background:#fbfcfe;transition:.2s}
form input:focus,form select:focus{outline:none;border-color:var(--accent2);box-shadow:0 0 0 3px rgba(74,125,255,.18);background:#fff}
form label{display:block;font-size:12.5px;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:.4px}
.code{background:#0d1526;color:#c3e2ff;padding:16px 18px;border-radius:12px;font-family:'Courier New',monospace;font-size:12.5px;line-height:1.55;border:1px solid #1e2b47}
.note{font-size:12px;color:var(--muted);margin-top:10px}
</style></head>
<body>
<div class="app">
<aside class="sidebar">
 <div class="brand"><div class="logo">КВ</div>
   <div><div class="brand-name">АО «Каменскволокно»</div>
   <div class="brand-sub">Учёт производства и качества</div></div>
 </div>
 <nav>
   <a href="/"><span class="dot"></span>Главная</a>
   <a href="/products"><span class="dot"></span>Продукция</a>
   <a href="/batches"><span class="dot"></span>Партии</a>
   <a href="/qc"><span class="dot"></span>Контроль качества</a>
   <a href="/raw"><span class="dot"></span>Сырьё</a>
   <a href="/sql"><span class="dot"></span>SQL-аналитика</a>
   <a href="/reports"><span class="dot"></span>Отчёты</a>
   <a href="/photos"><span class="dot"></span>Мои фото</a>
 </nav>
</aside>
<main>
 <div class="topbar">
   <div><div class="crumb">АО «Каменскволокно» · ПСВ / ПВВ</div><h1>{{ title }}</h1></div>
   <div class="whoami"><div class="avatar">А</div><span>Алдошкин М.Д.</span></div>
 </div>
 {{ body }}
</main>
</div>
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
        GROUP BY p.product_id ORDER BY v DESC LIMIT 6""").fetchall()
    maxv = max(r['v'] for r in rows) if rows else 1
    bars = "".join(
        f"<div class='barrow'><span class='n'>{i+1}</span><div class='t'><i style='width:{100*r['v']/maxv:.0f}%'></i></div><span class='v'>{r['v']} кг</span></div>"
        for i, r in enumerate(rows))
    body = f"""
    <div class="kpi-grid">
      <div class="kpi k1"><div class="label">Партий выпущено</div><div class="value">{batches}</div><div class="unit">за период</div></div>
      <div class="kpi k2"><div class="label">Объём выпуска</div><div class="value">{out}</div><div class="unit">кг / боб</div></div>
      <div class="kpi k3"><div class="label">Проверок КК</div><div class="value">{qc}</div><div class="unit">протоколов</div></div>
      <div class="kpi k4"><div class="label">Годно / Брак</div><div class="value">{good} / {bad}</div><div class="unit">результат</div></div>
    </div>
    <div class="card"><h2>Объём выпуска по видам продукции, кг</h2>{bars}</div>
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
