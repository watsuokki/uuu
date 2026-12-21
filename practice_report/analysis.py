# -*- coding: utf-8 -*-
"""
Анализ данных: SQL-запросы (разные виды) и отчёты.
Результаты сохраняются в CSV и Excel для включения в отчёт и приложения.
"""
import os
import sqlite3
import csv
import json

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "db", "kamenskvolokno.sqlite")
OUT = os.path.join(HERE, "db")
os.makedirs(OUT, exist_ok=True)


def q(con, sql):
    cur = con.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description]
    return cols, rows


def write_csv(name, cols, rows):
    path = os.path.join(OUT, name)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)


QUERIES = [
    {
        "id": 1,
        "title": "Выборка с соединением таблиц (JOIN): партии, продукция, линия и расход сырья",
        "type": "SELECT … JOIN",
        "sql": """
SELECT b.batch_id                                          AS "Партия",
       p.name                                              AS "Продукция",
       p.pgroup                                            AS "Группа",
       l.name                                              AS "Линия",
       b.bdate                                             AS "Дата",
       b.quantity                                          AS "Объём",
       b.unit                                              AS "Ед.",
       ROUND(SUM(bm.qty), 1)                               AS "Расход сырья, кг"
FROM batches AS b
JOIN products  AS p  ON p.product_id = b.product_id
JOIN lines     AS l  ON l.line_id    = b.line_id
JOIN batch_materials AS bm ON bm.batch_id = b.batch_id
GROUP BY b.batch_id, p.name, p.pgroup, l.name, b.bdate, b.quantity, b.unit
ORDER BY b.batch_id;
""",
    },
    {
        "id": 2,
        "title": "Агрегация (GROUP BY): количество партий и суммарный объём выпуска по видам продукции",
        "type": "GROUP BY / агрегатные функции",
        "sql": """
SELECT p.name                        AS "Продукция",
       p.pgroup                      AS "Группа",
       COUNT(b.batch_id)             AS "Партий",
       ROUND(SUM(b.quantity), 1)     AS "Объём, всего",
       b.unit                        AS "Ед."
FROM batches AS b
JOIN products AS p ON p.product_id = b.product_id
GROUP BY p.product_id, p.name, p.pgroup, b.unit
ORDER BY "Объём, всего" DESC;
""",
    },
    {
        "id": 3,
        "title": "Выборка по условию (WHERE): только арамидные партии, прошедшие контроль",
        "type": "WHERE / условие отбора",
        "sql": """
SELECT b.batch_id            AS "Партия",
       p.name                AS "Продукция",
       b.bdate              AS "Дата",
       b.quantity           AS "Объём",
       q.result             AS "Результат КК"
FROM batches AS b
JOIN products AS p ON p.product_id = b.product_id
JOIN qc_checks AS q ON q.batch_id = b.batch_id
WHERE p.pgroup = 'арамидная' AND q.result = 'годно'
ORDER BY b.batch_id;
""",
    },
    {
        "id": 4,
        "title": "Группировка с условием (GROUP BY … HAVING и подзапрос): лаборанты с числом проверок выше среднего",
        "type": "GROUP BY / HAVING / подзапрос",
        "sql": """
SELECT t.name                       AS "Лаборант ОТК",
       t.grade                      AS "Разряд",
       COUNT(q.qc_id)               AS "Проверок"
FROM qc_checks AS q
JOIN lab_techs AS t ON t.tech_id = q.tech_id
GROUP BY t.tech_id, t.name, t.grade
HAVING COUNT(q.qc_id) > (SELECT AVG(cnt) FROM (
        SELECT COUNT(*) AS cnt FROM qc_checks GROUP BY tech_id))
ORDER BY "Проверок" DESC;
""",
    },
    {
        "id": 5,
        "title": "Динамика по дням: суммарный объём выпуска по датам",
        "type": "GROUP BY по дате / динамика",
        "sql": """
SELECT b.bdate              AS "Дата",
       COUNT(b.batch_id)    AS "Партий за день",
       ROUND(SUM(b.quantity), 1) AS "Объём за день"
FROM batches AS b
GROUP BY b.bdate
ORDER BY b.bdate;
""",
    },
]


def main():
    con = sqlite3.connect(DB)

    summary = {}
    print("=" * 70)
    print("SQL-ЗАПРОСЫ")
    for qd in QUERIES:
        cols, rows = q(con, qd["sql"])
        write_csv(f"query{qd['id']}.csv", cols, rows)
        summary[f"query{qd['id']}"] = {"cols": cols, "n": len(rows)}
        print(f"\n--- Запрос {qd['id']} ({qd['type']}) ---")
        print(qd["title"])
        print("Строк:", len(rows))
        for r in rows[:6]:
            print("   ", r)

    # ---------- Отчёт 1: выпуск по видам продукции ----------
    cols, rows = q(con, QUERIES[1]["sql"])
    write_csv("report_release.csv", cols, rows)
    summary["report_release"] = {"cols": cols, "n": len(rows)}

    # ---------- Отчёт 2: сводка контроля качества ----------
    qc_sql = """
SELECT p.name                                   AS "Продукция",
       q.result                                 AS "Результат КК",
       COUNT(*)                                 AS "Кол-во проверок"
FROM qc_checks AS q
JOIN batches AS b ON b.batch_id = q.batch_id
JOIN products AS p ON p.product_id = b.product_id
GROUP BY p.product_id, p.name, q.result
ORDER BY p.name, q.result;
"""
    cols, rows = q(con, qc_sql)
    write_csv("report_qc.csv", cols, rows)
    summary["report_qc"] = {"cols": cols, "n": len(rows)}

    # ---------- Отчёт 3: расход сырья по партиям ----------
    raw_sql = """
SELECT m.name                                   AS "Сырьё",
       m.mtype                                  AS "Тип",
       ROUND(SUM(bm.qty), 1)                     AS "Израсходовано, кг",
       m.min_stock                              AS "Мин. остаток, кг",
       CASE WHEN SUM(bm.qty) > m.min_stock THEN 'норма' ELSE 'заказать' END AS "Статус"
FROM batch_materials AS bm
JOIN raw_materials AS m ON m.material_id = bm.material_id
GROUP BY m.material_id, m.name, m.mtype, m.min_stock
ORDER BY "Израсходовано, кг" DESC;
"""
    cols, rows = q(con, raw_sql)
    write_csv("report_raw.csv", cols, rows)
    summary["report_raw"] = {"cols": cols, "n": len(rows)}

    # ---------- Сводные показатели для раздела тестирования ----------
    total_batches = con.execute("SELECT COUNT(*) FROM batches").fetchone()[0]
    total_qc = con.execute("SELECT COUNT(*) FROM qc_checks").fetchone()[0]
    passed = con.execute("SELECT COUNT(*) FROM qc_checks WHERE result='годно'").fetchone()[0]
    cond = con.execute("SELECT COUNT(*) FROM qc_checks WHERE result='условно годно'").fetchone()[0]
    rejected = con.execute("SELECT COUNT(*) FROM qc_checks WHERE result='брак'").fetchone()[0]
    total_out = con.execute("SELECT ROUND(SUM(quantity),1) FROM batches").fetchone()[0]
    total_raw = con.execute("SELECT ROUND(SUM(qty),1) FROM batch_materials").fetchone()[0]
    summary["kpi"] = {
        "total_batches": total_batches,
        "total_qc": total_qc,
        "passed": passed,
        "cond": cond,
        "rejected": rejected,
        "total_out": total_out,
        "total_raw": total_raw,
        "pass_rate": round(100.0 * passed / total_qc, 1),
    }
    print("\nKPI:", json.dumps(summary["kpi"], ensure_ascii=False, indent=2))

    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    # ---------- Excel-книга с диаграммой (Отчёт 1) ----------
    try:
        from openpyxl import Workbook
        from openpyxl.chart import BarChart, Reference
        from openpyxl.styles import Font
        wb = Workbook()
        ws = wb.active
        ws.title = "Выпуск по видам"
        cols, rows = q(con, QUERIES[1]["sql"])
        ws.append(cols)
        for c in ws[1]:
            c.font = Font(bold=True)
        for r in rows:
            ws.append(list(r))
        chart = BarChart()
        chart.type = "bar"
        chart.title = "Объём выпуска по видам продукции"
        chart.y_axis.title = "Вид продукции"
        chart.x_axis.title = "Объём, всего"
        data = Reference(ws, min_col=4, min_row=1, max_row=ws.max_row)
        cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        chart.height = 12
        chart.width = 22
        ws.add_chart(chart, "H2")

        ws2 = wb.create_sheet("Контроль качества")
        cols, rows = q(con, qc_sql)
        ws2.append(cols)
        for c in ws2[1]:
            c.font = Font(bold=True)
        for r in rows:
            ws2.append(list(r))

        ws3 = wb.create_sheet("Расход сырья")
        cols, rows = q(con, raw_sql)
        ws3.append(cols)
        for c in ws3[1]:
            c.font = Font(bold=True)
        for r in rows:
            ws3.append(list(r))

        xlsx_path = os.path.join(OUT, "reports.xlsx")
        wb.save(xlsx_path)
        print("\nExcel-отчёт сохранён:", xlsx_path)
    except Exception as e:
        print("Ошибка Excel:", e)

    con.close()
    print("\nCSV и сводка сохранены в", OUT)


if __name__ == "__main__":
    main()
