from db import get_conn, init_db

def seed_products():
    conn = get_conn()
    c = conn.cursor()
    products = [
        ("Paracetamol 500mg", "8901234567890", "3004", 0.12, "10 tablets"),
        ("Ibuprofen 200mg", "8901234567891", "3004", 0.12, "10 tablets"),
        ("Vitamin C 500mg", "8901234567892", "2106", 0.05, "20 tablets"),
        ("Cough Syrup", "8901234567893", "3004", 0.12, "100ml"),
        ("Hand Sanitizer", "8901234567894", "3808", 0.18, "100ml"),
        ("Face Mask", "8901234567895", "6307", 0.05, "1 pc"),
        ("Glucose Powder", "8901234567896", "1702", 0.12, "200g"),
        ("Antacid Gel", "8901234567897", "3004", 0.12, "170ml"),
        ("Thermometer", "8901234567898", "9025", 0.18, "1 pc"),
        ("Bandage", "8901234567899", "3005", 0.05, "1 roll"),
    ]
    c.executemany("INSERT INTO Products (name, barcode, hsn, gst_rate, pack_size) VALUES (?, ?, ?, ?, ?)", products)
    conn.commit()
    conn.close()

def seed_batches():
    conn = get_conn()
    c = conn.cursor()
    batches = [
        (1, "BATCH001", "2025-01", "2026-01", 100, 10.0, 15.0),
        (2, "BATCH002", "2025-02", "2026-02", 80, 8.0, 12.0),
        (3, "BATCH003", "2025-03", "2026-03", 50, 12.0, 18.0),
        (4, "BATCH004", "2025-04", "2026-04", 30, 25.0, 35.0),
        (5, "BATCH005", "2025-05", "2026-05", 60, 20.0, 30.0),
    ]
    c.executemany("INSERT INTO StockBatches (product_id, batch_no, mfg, exp, qty, cost, mrp) VALUES (?, ?, ?, ?, ?, ?, ?)", batches)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    seed_products()
    seed_batches()
    print("Seeded sample products and batches.")
