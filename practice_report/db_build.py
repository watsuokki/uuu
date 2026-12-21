# -*- coding: utf-8 -*-
"""
Создание и наполнение базы данных SQLite для информационной системы
учёта производственных партий и контроля качества продукции АО «Каменскволокно».
Демонстрационные данные не являются реальными данными предприятия.
"""
import os
import sqlite3
import random
from datetime import date, timedelta

random.seed(42)

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "db", "kamenskvolokno.sqlite")


def build():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    cur = con.cursor()

    cur.executescript("""
    CREATE TABLE suppliers (
        supplier_id INTEGER PRIMARY KEY,
        name        TEXT NOT NULL,
        contact     TEXT,
        city        TEXT,
        inn         TEXT
    );

    CREATE TABLE raw_materials (
        material_id INTEGER PRIMARY KEY,
        name        TEXT NOT NULL,
        mtype       TEXT,
        unit        TEXT,
        supplier_id INTEGER,
        min_stock   REAL,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
    );

    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        name      TEXT NOT NULL,
        pgroup    TEXT,
        standard  TEXT,
        unit      TEXT
    );

    CREATE TABLE lines (
        line_id  INTEGER PRIMARY KEY,
        name     TEXT NOT NULL,
        workshop TEXT,
        status   TEXT
    );

    CREATE TABLE batches (
        batch_id  INTEGER PRIMARY KEY,
        product_id INTEGER,
        line_id    INTEGER,
        bdate      TEXT,
        quantity   REAL,
        unit       TEXT,
        shift      INTEGER,
        status     TEXT,
        FOREIGN KEY (product_id) REFERENCES products(product_id),
        FOREIGN KEY (line_id)    REFERENCES lines(line_id)
    );

    CREATE TABLE batch_materials (
        batch_id    INTEGER,
        material_id INTEGER,
        qty         REAL,
        unit        TEXT,
        PRIMARY KEY (batch_id, material_id),
        FOREIGN KEY (batch_id)    REFERENCES batches(batch_id),
        FOREIGN KEY (material_id) REFERENCES raw_materials(material_id)
    );

    CREATE TABLE lab_techs (
        tech_id  INTEGER PRIMARY KEY,
        name     TEXT NOT NULL,
        position TEXT,
        grade    TEXT
    );

    CREATE TABLE qc_checks (
        qc_id         INTEGER PRIMARY KEY,
        batch_id      INTEGER,
        tech_id       INTEGER,
        qc_date       TEXT,
        linear_density REAL,
        tenacity      REAL,
        elongation    REAL,
        result        TEXT,
        FOREIGN KEY (batch_id) REFERENCES batches(batch_id),
        FOREIGN KEY (tech_id)  REFERENCES lab_techs(tech_id)
    );
    """)

    # ---------- Поставщики ----------
    suppliers = [
        (1, 'ООО «ХимСнаб»',           '+7(495)100-11-22', 'Москва',          '7701234567'),
        (2, 'АО «Димекс»',             '+7(4922)55-44-33', 'Владимир',        '3309876543'),
        (3, 'ООО «ЛитийТрейд»',        '+7(343)222-33-44', 'Екатеринбург',    '6601122334'),
        (4, 'ПАО «Полипласт»',         '+7(8482)33-22-11', 'Тольятти',        '6321004455'),
        (5, 'ООО «Полимерснаб»',       '+7(843)777-88-99', 'Казань',          '1655006677'),
        (6, 'АО «Синтез»',             '+7(831)300-44-55', 'Дзержинск',       '5244008899'),
        (7, 'ООО «ТексХим»',           '+7(4932)66-55-44', 'Иваново',         '3700661122'),
        (8, 'АО «Уралхим»',            '+7(342)900-12-34', 'Березники',       '5900334455'),
        (9, 'ООО «Арамид-Снаб»',       '+7(863)600-77-88', 'Каменск-Шахтинский', '6145009977'),
        (10, 'АО «ХимТехПром»',        '+7(863)500-66-99', 'Каменск-Шахтинский', '6151006644'),
    ]
    cur.executemany("INSERT INTO suppliers VALUES (?,?,?,?,?)", suppliers)

    # ---------- Сырьё ----------
    materials = [
        (1,  'пара-фенилендиамин',        'мономер',      'кг',   1, 200),
        (2,  'N,N-диметилацетамид',       'растворитель', 'кг',   2, 300),
        (3,  'хлорид лития',              'добавка',      'кг',   3, 50),
        (4,  'пропилен',                  'мономер',      'кг',   4, 500),
        (5,  'полипропилен (гранулы)',    'полимер',      'кг',   5, 800),
        (6,  'серная кислота',            'реагент',      'кг',   6, 400),
        (7,  'амидно-солевой растворитель','растворитель','кг',  8, 350),
        (8,  'мягчитель-2',               'добавка',      'кг',   1, 120),
        (9,  'краситель технический',     'добавка',      'кг',   7, 60),
        (10, 'стабилизатор',              'добавка',      'кг',   7, 80),
        (11, 'упаковочная плёнка',        'вспомогат.',   'рул',  5, 40),
        (12, 'катализатор',               'реагент',      'кг',   6, 30),
    ]
    cur.executemany("INSERT INTO raw_materials VALUES (?,?,?,?,?,?)", materials)

    # ---------- Виды продукции ----------
    products = [
        (1,  'Нить арамидная СВМ',            'арамидная',          'ТУ 2272-018-51605609-2011', 'кг'),
        (2,  'Нить арамидная Руслан®',        'арамидная',          'ТУ 2272-034-51605609-2010', 'кг'),
        (3,  'Нить арамидная Русар®',         'арамидная',          'ТУ 2272-021-51605609-2012', 'кг'),
        (4,  'Нить арамидная Армос®',         'арамидная',          'ТУ 2272-025-51605609-2013', 'кг'),
        (5,  'Нить ковровая ПП',              'полипропиленовая',   'ТУ 8350-001-00123456-2014', 'кг'),
        (6,  'Шпагат сеновязальный',          'полипропиленовая',   'ГОСТ 33647-2015',          'боб'),
        (7,  'Шпагат тепличный',              'полипропиленовая',   'ТУ 2297-002-00123456-2015', 'боб'),
        (8,  'Лента упаковочная',             'полипропиленовая',   'ТУ 2297-003-00123456-2015', 'рул'),
        (9,  'Нить техническая ПП',           'полипропиленовая',   'ТУ 2297-004-00123456-2016', 'кг'),
        (10, 'Мешки полипропиленовые',       'полипропиленовая',   'ГОСТ 33756-2015',          'тыс.шт'),
        (11, 'Нетканый материал (геотекстиль)','полипропиленовая', 'ГОСТ 33795-2015',          'м²'),
        (12, 'Фильтрэлемент картриджный',    'полипропиленовая',   'ТУ 2297-005-00123456-2017', 'шт'),
    ]
    cur.executemany("INSERT INTO products VALUES (?,?,?,?,?)", products)

    # ---------- Производственные линии ----------
    lines = [
        (1, 'Агрегат ПН-300-В2',            'Цех арамидных нитей',   'работает'),
        (2, 'Линия формования СВМ-1',       'Цех арамидных нитей',   'работает'),
        (3, 'Экструдер ПП-200',             'Цех ПП изделий',        'работает'),
        (4, 'Линия шпагата ШЛ-3',           'Цех ПП изделий',        'работает'),
        (5, 'Крутильная машина КМ-5',       'Цех ПП изделий',        'профилактика'),
        (6, 'Линия нетканых материалов НМ-2','Цех ПП изделий',       'работает'),
        (7, 'Ткацкий станок ТС-4',          'Цех тканей',            'работает'),
        (8, 'Упаковочная линия УЛ-1',       'Цех ПП изделий',        'работает'),
        (9, 'Линия выпуска фильтров ЛФ-1',  'Цех ПП изделий',        'работает'),
        (10, 'Агрегат контроля ОК-2',       'Цех арамидных нитей',   'работает'),
    ]
    cur.executemany("INSERT INTO lines VALUES (?,?,?,?)", lines)

    # ---------- Лаборанты ОТК ----------
    techs = [
        (1, 'Сидорова А.В.',  'инженер-химик ОТК', 'высшая'),
        (2, 'Кузнецов И.П.',  'лаборант ОТК',      'первая'),
        (3, 'Орлова Е.С.',   'лаборант ОТК',       'высшая'),
        (4, 'Морозов Д.А.',  'инженер-химик ОТК',  'первая'),
        (5, 'Васильева О.Н.', 'лаборант ОТК',       'вторая'),
        (6, 'Петров С.К.',   'лаборант ОТК',       'первая'),
        (7, 'Рябова Т.М.',   'лаборант ОТК',       'вторая'),
        (8, 'Гришин В.Н.',   'инженер-химик ОТК',  'первая'),
        (9, 'Лазарева Н.Г.', 'лаборант ОТК',       'высшая'),
        (10, 'Волков П.А.',  'лаборант ОТК',       'вторая'),
    ]
    cur.executemany("INSERT INTO lab_techs VALUES (?,?,?,?)", techs)

    # ---------- Партии (12-15) ----------
    # bdate от 26.11.2026 до 21.12.2026
    start = date(2026, 11, 26)
    batch_defs = [
        # product_id, line_id, день_смещения, qty, unit, shift
        (1, 1, 0,  120.0, 'кг', 1),
        (2, 2, 1,  95.0,  'кг', 2),
        (3, 2, 2,  80.0,  'кг', 1),
        (4, 1, 3,  60.0,  'кг', 2),
        (5, 3, 4,  1500.0,'кг', 1),
        (6, 4, 5,  320.0, 'боб',2),
        (7, 4, 6,  210.0, 'боб',1),
        (8, 3, 7,  540.0, 'рул',2),
        (9, 3, 8,  900.0, 'кг', 1),
        (10,8, 9,  48.0,  'тыс.шт',2),
        (11,6, 10, 12000.0,'м²', 1),
        (12,6, 11, 350.0, 'шт', 2),
        (2, 2, 12, 110.0, 'кг', 1),
        (1, 1, 13, 130.0, 'кг', 2),
        (5, 3, 14, 1600.0,'кг', 1),
    ]
    batches = []
    for i, (pid, lid, off, qty, unit, shift) in enumerate(batch_defs, start=1):
        bdate = (start + timedelta(days=off)).isoformat()
        status = 'принята' if i % 5 != 0 else 'в контроле'
        batches.append((i, pid, lid, bdate, qty, unit, shift, status))
    cur.executemany("INSERT INTO batches VALUES (?,?,?,?,?,?,?,?)", batches)

    # ---------- Состав партии (M:N сырьё–партия) ----------
    # Каждая партия использует 1-3 вида сырья.
    composition = {
        1:  [(1, 60), (2, 90), (3, 8)],
        2:  [(1, 50), (2, 75), (3, 6)],
        3:  [(1, 42), (7, 55), (8, 12)],
        4:  [(1, 30), (2, 48), (3, 5)],
        5:  [(4, 800), (5, 700)],
        6:  [(5, 200), (9, 15)],
        7:  [(5, 130), (9, 10)],
        8:  [(5, 350), (9, 18)],
        9:  [(4, 480), (5, 420)],
        10: [(5, 30), (11, 5)],
        11: [(5, 8000), (11, 3)],
        12: [(5, 220), (12, 4)],
        13: [(1, 55), (2, 85), (3, 7)],
        14: [(1, 65), (2, 95), (3, 9)],
        15: [(4, 850), (5, 750)],
    }
    bm = []
    for bid, mats in composition.items():
        for mid, qty in mats:
            unit = 'кг' if mid != 11 else 'рул'
            bm.append((bid, mid, qty, unit))
    cur.executemany("INSERT INTO batch_materials VALUES (?,?,?,?)", bm)

    # ---------- Контроль качества ----------
    # Для каждой партии одна-две проверки. Показатели зависят от группы продукции.
    def product_group(pid):
        return products[pid - 1][2]

    qc_rows = []
    qc_id = 1
    results_pool = ['годно', 'годно', 'годно', 'годно', 'условно годно', 'брак']
    for bid, pid, lid, bdate, qty, unit, shift, status in batches:
        grp = product_group(pid)
        n = 1
        for k in range(n):
            tech = random.randint(1, 6)
            qc_date = bdate
            if grp == 'арамидная':
                ld = round(random.uniform(13.0, 16.0) if pid in (1, 2) else random.uniform(28.0, 62.0), 1)
                ten = round(random.uniform(265.0, 300.0), 1)
                el = round(random.uniform(2.8, 5.2), 1)
            else:
                ld = round(random.uniform(1800.0, 7200.0), 0)
                ten = round(random.uniform(28.0, 62.0), 1)
                el = round(random.uniform(14.0, 26.0), 1)
            # решение о результате
            if bid % 6 == 0 and k == 0:
                # гарантированный брак для реалистичности отчёта по КК
                res = 'брак'
                ten = round(ten * 0.6, 1)
            elif ten < 260 and grp == 'арамидная':
                res = 'брак'
            elif grp != 'арамидная' and ten < 30:
                res = 'условно годно'
            else:
                res = random.choice(['годно', 'годно', 'годно', 'условно годно'])
            qc_rows.append((qc_id, bid, tech, qc_date, ld, ten, el, res))
            qc_id += 1
    cur.executemany("INSERT INTO qc_checks VALUES (?,?,?,?,?,?,?,?)", qc_rows)

    con.commit()

    # ---------- Проверка ----------
    counts = {}
    for t in ['suppliers', 'raw_materials', 'products', 'lines', 'batches',
              'batch_materials', 'lab_techs', 'qc_checks']:
        counts[t] = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print("Записей в таблицах:", counts)
    print("База данных создана:", DB_PATH)
    con.close()


if __name__ == "__main__":
    build()
