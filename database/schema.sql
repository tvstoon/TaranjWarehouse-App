CREATE TABLE IF NOT EXISTS brands(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE
);

CREATE TABLE IF NOT EXISTS categories(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE
);

CREATE TABLE IF NOT EXISTS items(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    sku TEXT UNIQUE,
    barcode TEXT NOT NULL UNIQUE,
    category_id INTEGER REFERENCES categories(id),
    brand_id INTEGER REFERENCES brands(id),
    model TEXT,
    specs TEXT,
    qty INTEGER NOT NULL DEFAULT 0 CHECK(qty >= 0),
    min_stock INTEGER NOT NULL DEFAULT 1,
    buy_price INTEGER,
    sell_price INTEGER,
    location TEXT,
    notes TEXT,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL CHECK(type IN ('IN', 'OUT', 'ADJ')),
    item_id INTEGER NOT NULL REFERENCES items(id),
    qty INTEGER NOT NULL,
    balance_after INTEGER NOT NULL,
    person TEXT,
    org TEXT,
    phone TEXT,
    doc_no TEXT,
    notes TEXT,
    created_at TEXT NOT NULL,
    corrects_id INTEGER REFERENCES transactions(id)
);

CREATE TABLE IF NOT EXISTS audit_log(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action TEXT,
    details TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS settings(
    k TEXT PRIMARY KEY,
    v TEXT
);

CREATE TABLE IF NOT EXISTS backups(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT,
    kind TEXT,
    status TEXT,
    message TEXT,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_tx_item ON transactions(item_id);
CREATE INDEX IF NOT EXISTS ix_tx_date ON transactions(created_at);
CREATE INDEX IF NOT EXISTS ix_items_brand ON items(brand_id);
CREATE INDEX IF NOT EXISTS ix_items_category ON items(category_id);

CREATE TRIGGER IF NOT EXISTS trg_tx_nodelete BEFORE DELETE ON transactions
BEGIN
    SELECT RAISE(ABORT, 'حذف تراکنش مجاز نیست');
END;

CREATE TRIGGER IF NOT EXISTS trg_tx_noupdate BEFORE UPDATE ON transactions
BEGIN
    SELECT RAISE(ABORT, 'ویرایش تراکنش مجاز نیست؛ از ثبت اصلاحیه استفاده کنید');
END;

CREATE TRIGGER IF NOT EXISTS trg_audit_nodelete BEFORE DELETE ON audit_log
BEGIN
    SELECT RAISE(ABORT, 'حذف لاگ مجاز نیست');
END;

CREATE TRIGGER IF NOT EXISTS trg_audit_noupdate BEFORE UPDATE ON audit_log
BEGIN
    SELECT RAISE(ABORT, 'ویرایش لاگ مجاز نیست');
END;
