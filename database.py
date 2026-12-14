import os
import sqlite3
import pandas as pd

DB_PATH = os.path.join("data", "inventory_billing.db")
INV_CSV = os.path.join("data", "product_inventory.csv")
BILL_CSV = os.path.join("data", "billing_invoices.csv")

class InventoryBillingDB:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    SKU_ID TEXT PRIMARY KEY,
                    Product_Name TEXT NOT NULL,
                    Category TEXT NOT NULL,
                    Supplier TEXT,
                    Cost_Price_INR REAL NOT NULL,
                    Selling_Price_INR REAL NOT NULL,
                    GST_Pct INTEGER NOT NULL,
                    Stock_Qty INTEGER NOT NULL,
                    Reorder_Level INTEGER NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS invoices (
                    Invoice_No TEXT PRIMARY KEY,
                    Invoice_Date TEXT NOT NULL,
                    Customer_Name TEXT NOT NULL,
                    Customer_GSTIN TEXT,
                    City TEXT,
                    SKU_ID TEXT,
                    Product_Name TEXT,
                    Category TEXT,
                    Quantity INTEGER NOT NULL,
                    Unit_Price_INR REAL NOT NULL,
                    Taxable_Amount_INR REAL NOT NULL,
                    GST_Pct INTEGER NOT NULL,
                    GST_Amount_INR REAL NOT NULL,
                    Grand_Total_INR REAL NOT NULL,
                    Net_Profit_INR REAL NOT NULL,
                    Payment_Mode TEXT
                )
            """)
            if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0 and os.path.exists(INV_CSV):
                pd.read_csv(INV_CSV).to_sql("products", conn, if_exists="replace", index=False)
            if conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0] == 0 and os.path.exists(BILL_CSV):
                pd.read_csv(BILL_CSV).to_sql("invoices", conn, if_exists="replace", index=False)

    def fetch_products(self, search=""):
        q = "SELECT * FROM products"
        params = []
        if search:
            q += " WHERE SKU_ID LIKE ? OR Product_Name LIKE ? OR Category LIKE ?"
            like = f"%{search}%"
            params = [like, like, like]
        q += " ORDER BY SKU_ID ASC"
        with self._connect() as conn:
            return pd.read_sql_query(q, conn, params=params)

    def fetch_invoices(self, limit=100):
        with self._connect() as conn:
            return pd.read_sql_query(f"SELECT * FROM invoices ORDER BY Invoice_Date DESC, Invoice_No DESC LIMIT {limit}", conn)

    def upsert_product(self, rec: tuple):
        with self._connect() as conn:
            conn.execute("""
                INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(SKU_ID) DO UPDATE SET
                    Product_Name=excluded.Product_Name,
                    Category=excluded.Category,
                    Supplier=excluded.Supplier,
                    Cost_Price_INR=excluded.Cost_Price_INR,
                    Selling_Price_INR=excluded.Selling_Price_INR,
                    GST_Pct=excluded.GST_Pct,
                    Stock_Qty=excluded.Stock_Qty,
                    Reorder_Level=excluded.Reorder_Level
            """, rec)

    def create_invoice(self, bill_tuple: tuple, sku_id: str, qty_sold: int):
        with self._connect() as conn:
            cur = conn.execute("SELECT Stock_Qty FROM products WHERE SKU_ID=?", (sku_id,))
            row = cur.fetchone()
            if not row or row[0] < qty_sold:
                raise ValueError(f"Insufficient stock for {sku_id} (Available: {row[0] if row else 0})")
            conn.execute("UPDATE products SET Stock_Qty = Stock_Qty - ? WHERE SKU_ID=?", (qty_sold, sku_id))
            conn.execute("""
                INSERT INTO invoices VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, bill_tuple)

    def get_kpis(self):
        with self._connect() as conn:
            inv_df = pd.read_sql_query("SELECT * FROM products", conn)
            bill_df = pd.read_sql_query("SELECT * FROM invoices", conn)
        stock_val = (inv_df["Cost_Price_INR"] * inv_df["Stock_Qty"]).sum()
        low_stock = int((inv_df["Stock_Qty"] <= inv_df["Reorder_Level"]).sum())
        total_billed = bill_df["Grand_Total_INR"].sum()
        total_profit = bill_df["Net_Profit_INR"].sum()
        return {
            "skus": len(inv_df),
            "stock_val": stock_val,
            "low_stock": low_stock,
            "billed": total_billed,
            "profit": total_profit
        }
