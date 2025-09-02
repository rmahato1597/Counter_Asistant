import streamlit as st
import pandas as pd
from db import get_conn, init_db
from seed_data import seed_products, seed_batches
from invoice import generate_invoice_pdf

# Initialize DB and seed data if first run
init_db()
if st.sidebar.button("Seed Sample Data"):
    seed_products()
    seed_batches()
    st.success("Sample data seeded!")

st.sidebar.title("Counter Assistant")
page = st.sidebar.radio("Go to", ["Products", "Stock-in", "Billing", "Returns", "Reports"])

conn = get_conn()

if page == "Products":
    st.header("Products")
    df = pd.read_sql("SELECT * FROM Products", conn)
    st.dataframe(df)
    # Add new product
    with st.form("add_product"):
        st.subheader("Add Product")
        name = st.text_input("Name")
        barcode = st.text_input("Barcode")
        hsn = st.text_input("HSN")
        gst_rate = st.number_input("GST Rate", value=0.12)
        pack_size = st.text_input("Pack Size")
        if st.form_submit_button("Add"):
            conn.execute("INSERT INTO Products (name, barcode, hsn, gst_rate, pack_size) VALUES (?, ?, ?, ?, ?)",
                         (name, barcode, hsn, gst_rate, pack_size))
            conn.commit()
            st.success("Product added.")

elif page == "Stock-in":
    st.header("Stock-in (Purchase)")
    suppliers = pd.read_sql("SELECT * FROM Suppliers", conn)
    supplier = st.selectbox("Supplier", suppliers["name"] if not suppliers.empty else ["Add supplier first"])
    bill_no = st.text_input("Bill No")
    bill_date = st.date_input("Bill Date")
    st.subheader("Add Items")
    products = pd.read_sql("SELECT * FROM Products", conn)
    product = st.selectbox("Product", products["name"])
    batch_no = st.text_input("Batch No")
    mfg = st.text_input("MFG Date")
    exp = st.text_input("EXP Date")
    qty = st.number_input("Qty", min_value=1)
    cost = st.number_input("Cost", min_value=0.0)
    mrp = st.number_input("MRP", min_value=0.0)
    if st.button("Add Batch"):
        pid = products[products["name"] == product]["product_id"].values[0]
        conn.execute("INSERT INTO StockBatches (product_id, batch_no, mfg, exp, qty, cost, mrp) VALUES (?, ?, ?, ?, ?, ?, ?)",
                     (pid, batch_no, mfg, exp, qty, cost, mrp))
        conn.commit()
        st.success("Batch added.")

elif page == "Billing":
    st.header("Billing")
    # Cart logic
    cart = []
    products = pd.read_sql("SELECT * FROM Products", conn)
    search = st.text_input("Search product or scan barcode")
    if search:
        result = products[products["name"].str.contains(search, case=False) | products["barcode"].str.contains(search)]
        st.write(result)
        if not result.empty:
            selected = st.selectbox("Select product", result["name"])
            pid = result[result["name"] == selected]["product_id"].values[0]
            batches = pd.read_sql(f"SELECT * FROM StockBatches WHERE product_id={pid} AND qty>0 ORDER BY exp ASC", conn)
            batch = st.selectbox("Batch", batches["batch_no"])
            batch_id = batches[batches["batch_no"] == batch]["batch_id"].values[0]
            qty = st.number_input("Qty", min_value=1)
            rate = batches[batches["batch_no"] == batch]["mrp"].values[0]
            discount = st.number_input("Discount", min_value=0.0)
            if st.button("Add to Cart"):
                cart.append({"product_id": pid, "batch_id": batch_id, "name": selected, "qty": qty, "rate": rate, "discount": discount})
    if cart:
        st.write("Cart:", cart)
        subtotal = sum((item["rate"] * item["qty"] - item["discount"]) for item in cart)
        gst_total = sum((item["rate"] * item["qty"] - item["discount"]) * products[products["product_id"] == item["product_id"]]["gst_rate"].values[0] for item in cart)
        total = subtotal + gst_total
        st.write(f"Subtotal: {subtotal}, GST: {gst_total}, Grand Total: {total}")
        if st.button("Checkout"):
            # Save sale
            conn.execute("INSERT INTO Sales (datetime, customer_id, total, gst_total, payment_mode) VALUES (datetime('now'), NULL, ?, ?, ?)",
                         (total, gst_total, "Cash"))
            sale_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            for item in cart:
                conn.execute("INSERT INTO SaleItems (sale_id, product_id, batch_id, qty, rate, gst_rate, discount) VALUES (?, ?, ?, ?, ?, ?, ?)",
                             (sale_id, item["product_id"], item["batch_id"], item["qty"], item["rate"], products[products["product_id"] == item["product_id"]]["gst_rate"].values[0], item["discount"]))
                # Deduct stock FIFO
                conn.execute("UPDATE StockBatches SET qty = qty - ? WHERE batch_id = ?", (item["qty"], item["batch_id"]))
            conn.commit()
            generate_invoice_pdf(sale_id, cart, total, gst_total)
            st.success(f"Sale saved. Invoice {sale_id} generated.")

elif page == "Returns":
    st.header("Returns")
    invoice_no = st.number_input("Invoice No", min_value=1)
    if st.button("Search Invoice"):
        saleitems = pd.read_sql(f"SELECT * FROM SaleItems WHERE sale_id={invoice_no}", conn)
        st.write(saleitems)
        # Select items to return
        return_qty = st.number_input("Return Qty", min_value=1)
        if st.button("Process Return"):
            # Update stock
            for idx, row in saleitems.iterrows():
                conn.execute("UPDATE StockBatches SET qty = qty + ? WHERE batch_id = ?", (return_qty, row["batch_id"]))
            conn.commit()
            st.success("Return processed and stock updated.")

elif page == "Reports":
    st.header("Reports")
    sales = pd.read_sql("SELECT * FROM Sales WHERE datetime >= date('now')", conn)
    st.write("Today's Sales", sales)
    top_items = pd.read_sql("SELECT product_id, SUM(qty) as total_qty FROM SaleItems GROUP BY product_id ORDER BY total_qty DESC LIMIT 10", conn)
    st.write("Top 10 Items", top_items)
    low_stock = pd.read_sql("SELECT * FROM StockBatches WHERE qty < 10", conn)
    st.write("Low Stock (<10)", low_stock)
    expiring = pd.read_sql("SELECT * FROM StockBatches WHERE exp <= date('now', '+30 day')", conn)
    st.write("Expiring in 30 days", expiring)
    gst_summary = pd.read_sql("SELECT gst_rate, SUM(qty*rate) as taxable, SUM(qty*rate*gst_rate) as gst FROM SaleItems GROUP BY gst_rate", conn)
    st.write("GST Summary", gst_summary)
