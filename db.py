import sqlite3
from pathlib import Path

DB_PATH = "counter.db"

def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = get_conn()
    c = conn.cursor()
    # Products
    c.execute("""
    CREATE TABLE IF NOT EXISTS Products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        barcode TEXT,
        hsn TEXT,
        gst_rate REAL,
        pack_size TEXT
    )""")
    # StockBatches
    c.execute("""
    CREATE TABLE IF NOT EXISTS StockBatches (
        batch_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        batch_no TEXT,
        mfg TEXT,
        exp TEXT,
        qty INTEGER,
        cost REAL,
        mrp REAL
    )""")
    # Sales
    c.execute("""
    CREATE TABLE IF NOT EXISTS Sales (
        sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
        datetime TEXT,
        customer_id INTEGER,
        total REAL,
        gst_total REAL,
        payment_mode TEXT
    )""")
    # SaleItems
    c.execute("""
    CREATE TABLE IF NOT EXISTS SaleItems (
        saleitem_id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER,
        product_id INTEGER,
        batch_id INTEGER,
        qty INTEGER,
        rate REAL,
        gst_rate REAL,
        discount REAL
    )""")
    # Purchases
    c.execute("""
    CREATE TABLE IF NOT EXISTS Purchases (
        purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER,
        bill_no TEXT,
        bill_date TEXT
    )""")
    # PurchaseItems
    c.execute("""
    CREATE TABLE IF NOT EXISTS PurchaseItems (
        purchaseitem_id INTEGER PRIMARY KEY AUTOINCREMENT,
        purchase_id INTEGER,
        product_id INTEGER,
        batch_id INTEGER,
        qty INTEGER,
        cost REAL,
        mrp REAL
    )""")
    # Returns
    c.execute("""
    CREATE TABLE IF NOT EXISTS Returns (
        return_id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER,
        datetime TEXT,
        refund REAL,
        payment_mode TEXT
    )""")
    # ReturnItems
    c.execute("""
    CREATE TABLE IF NOT EXISTS ReturnItems (
        returnitem_id INTEGER PRIMARY KEY AUTOINCREMENT,
        return_id INTEGER,
        saleitem_id INTEGER,
        qty INTEGER
    )""")
    # Customers
    c.execute("""
    CREATE TABLE IF NOT EXISTS Customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT
    )""")
    # Suppliers
    c.execute("""
    CREATE TABLE IF NOT EXISTS Suppliers (
        supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        gstin TEXT
    )""")
    conn.commit()
    conn.close()
