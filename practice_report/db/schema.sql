-- Схема базы данных ИС учёта производства и качества (АО «Каменскволокно»)
-- SQLite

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

