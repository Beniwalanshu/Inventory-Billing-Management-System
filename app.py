import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import InventoryBillingDB

class InventoryBillingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Inventory & GST Billing Management System")
        self.root.geometry("1260x740")
        self.root.configure(bg="#F1F5F9")
        self.db = InventoryBillingDB()

        self._setup_styles()
        self._build_header()
        self._build_kpi_cards()
        self._build_tabs()
        self.refresh_all()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#FFFFFF", foreground="#0F172A", rowheight=27, fieldbackground="#FFFFFF", font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#0F4C81", foreground="#FFFFFF", font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#0284C7")])
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=[16, 6])

    def _build_header(self):
        hdr = tk.Frame(self.root, bg="#0F4C81", height=58)
        hdr.pack(fill="x")
        tk.Label(hdr, text="INVENTORY & GST BILLING MANAGEMENT SYSTEM", bg="#0F4C81", fg="white",
                 font=("Segoe UI", 14, "bold")).pack(side="left", padx=20, pady=14)
        tk.Button(hdr, text="Low-Stock Alerts", bg="#06B6D4", fg="#0F172A", font=("Segoe UI", 9, "bold"),
                  relief="flat", padx=14, pady=5, cursor="hand2", command=self.show_low_stock).pack(side="right", padx=20, pady=12)

    def _build_kpi_cards(self):
        frame = tk.Frame(self.root, bg="#F1F5F9")
        frame.pack(fill="x", padx=16, pady=(12, 6))
        self.kpi_vars = {}
        cards = [
            ("Total Active SKUs", "skus", "#0F4C81"),
            ("Current Stock Valuation", "stock_val", "#0284C7"),
            ("Low-Stock Alerts", "low_stock", "#DC2626"),
            ("Total Billed Revenue (incl. GST)", "billed", "#0F4C81"),
            ("Cumulative Net Profit", "profit", "#0284C7")
        ]
        for i, (lbl, key, col) in enumerate(cards):
            c = tk.Frame(frame, bg="white", bd=1, relief="solid", highlightbackground="#CBD5E1", highlightthickness=1)
            c.grid(row=0, column=i, padx=6, sticky="nsew")
            frame.columnconfigure(i, weight=1)
            tk.Label(c, text=lbl, bg="white", fg="#64748B", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
            v = tk.StringVar(value="--")
            self.kpi_vars[key] = v
            tk.Label(c, textvariable=v, bg="white", fg=col, font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=12, pady=(0, 8))

    def _build_tabs(self):
        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=16, pady=8)

        # Tab 1: GST Billing & Invoice Generator
        self.tab_billing = tk.Frame(nb, bg="#F1F5F9")
        nb.add(self.tab_billing, text="GST Billing & POS")
        self._build_billing_tab()

        # Tab 2: Stock & Inventory Master
        self.tab_stock = tk.Frame(nb, bg="#F1F5F9")
        nb.add(self.tab_stock, text="Inventory Stock Master")
        self._build_stock_tab()

    def _build_billing_tab(self):
        left = tk.LabelFrame(self.tab_billing, text=" Generate Tax Invoice ", bg="white", fg="#0F4C81", font=("Segoe UI", 10, "bold"), padx=14, pady=12)
        left.pack(side="left", fill="y", padx=(0, 12), pady=8)

        self.b_vars = {
            "cust": tk.StringVar(value="Apex Tech Solutions"),
            "gstin": tk.StringVar(value="27AABCA1234F1Z5"),
            "city": tk.StringVar(value="Mumbai"),
            "sku": tk.StringVar(),
            "qty": tk.StringVar(value="1"),
            "pay": tk.StringVar(value="UPI"),
            "preview": tk.StringVar(value="Select a SKU & Qty to calculate GST")
        }

        prods = self.db.fetch_products()
        self.sku_map = {f"{r['SKU_ID']} - {r['Product_Name']} (₹{r['Selling_Price_INR']:,.0f})": r for _, r in prods.iterrows()}

        fields = [
            ("Customer / Firm *", "cust", "entry"),
            ("Customer GSTIN", "gstin", "entry"),
            ("City", "city", ["Mumbai", "Delhi NCR", "Bengaluru", "Hyderabad", "Pune", "Chennai", "Ahmedabad", "Chandigarh"]),
            ("Select Product *", "sku", list(self.sku_map.keys())),
            ("Quantity *", "qty", "entry"),
            ("Payment Mode", "pay", ["UPI", "Bank Transfer / NEFT", "Credit Card", "Cash"])
        ]

        for r, (lbl, key, wtype) in enumerate(fields):
            tk.Label(left, text=lbl, bg="white", fg="#334155", font=("Segoe UI", 9)).grid(row=r, column=0, sticky="w", pady=5)
            if wtype == "entry":
                e = tk.Entry(left, textvariable=self.b_vars[key], width=28, font=("Segoe UI", 9), relief="solid", bd=1)
                e.grid(row=r, column=1, pady=5, padx=(8, 0))
                if key == "qty":
                    e.bind("<KeyRelease>", lambda _: self.update_bill_preview())
            else:
                cb = ttk.Combobox(left, textvariable=self.b_vars[key], values=wtype, width=26, state="readonly")
                cb.grid(row=r, column=1, pady=5, padx=(8, 0))
                if key == "sku":
                    cb.bind("<<ComboboxSelected>>", lambda _: self.update_bill_preview())

        tk.Label(left, textvariable=self.b_vars["preview"], bg="#E0F2FE", fg="#0F4C81", font=("Segoe UI", 9, "bold"),
                 wraplength=310, justify="left", padx=10, pady=8).grid(row=len(fields), column=0, columnspan=2, sticky="ew", pady=12)

        tk.Button(left, text="Generate Invoice & Deduct Stock", bg="#0F4C81", fg="white", font=("Segoe UI", 10, "bold"),
                  relief="flat", pady=8, cursor="hand2", command=self.generate_invoice).grid(row=len(fields)+1, column=0, columnspan=2, sticky="ew")

        # Right: Recent Invoices Table
        right = tk.Frame(self.tab_billing, bg="white", bd=1, relief="solid", highlightbackground="#CBD5E1", highlightthickness=1)
        right.pack(side="right", fill="both", expand=True, pady=8)
        tk.Label(right, text="Recent Tax Invoices", bg="white", fg="#0F4C81", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=8)

        cols = ("Invoice_No", "Invoice_Date", "Customer_Name", "Product_Name", "Quantity", "Taxable_Amount_INR", "GST_Amount_INR", "Grand_Total_INR", "Payment_Mode")
        self.bill_tree = ttk.Treeview(right, columns=cols, show="headings")
        hdrs = ["Invoice #", "Date", "Customer", "Product", "Qty", "Taxable (₹)", "GST (₹)", "Grand Total (₹)", "Payment"]
        wds = [95, 82, 135, 160, 45, 85, 75, 95, 95]
        for c, h, w in zip(cols, hdrs, wds):
            self.bill_tree.heading(c, text=h)
            self.bill_tree.column(c, width=w, anchor="center" if c in ["Invoice_No", "Invoice_Date", "Quantity"] else "w")
        self.bill_tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def _build_stock_tab(self):
        top = tk.Frame(self.tab_stock, bg="white", pady=8, padx=12)
        top.pack(fill="x", pady=(8, 0))
        tk.Label(top, text="Search SKU / Product:", bg="white", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.stock_search = tk.StringVar()
        self.stock_search.trace_add("write", lambda *_: self.refresh_stock_table())
        tk.Entry(top, textvariable=self.stock_search, width=30, relief="solid", bd=1).pack(side="left", padx=8)

        cols = ("SKU_ID", "Product_Name", "Category", "Supplier", "Cost_Price_INR", "Selling_Price_INR", "GST_Pct", "Stock_Qty", "Reorder_Level")
        self.stock_tree = ttk.Treeview(self.tab_stock, columns=cols, show="headings")
        hdrs = ["SKU", "Product Name", "Category", "Supplier", "Cost (₹)", "Selling Price (₹)", "GST %", "In Stock", "Reorder Lvl"]
        wds = [75, 220, 115, 155, 90, 105, 65, 80, 85]
        for c, h, w in zip(cols, hdrs, wds):
            self.stock_tree.heading(c, text=h)
            self.stock_tree.column(c, width=w, anchor="center" if c in ["SKU_ID", "GST_Pct", "Stock_Qty", "Reorder_Level"] else "w")
        self.stock_tree.pack(fill="both", expand=True, pady=8)

    def update_bill_preview(self):
        sel = self.b_vars["sku"].get()
        if sel not in self.sku_map:
            return
        try:
            qty = int(self.b_vars["qty"].get())
            prod = self.sku_map[sel]
            taxable = prod["Selling_Price_INR"] * qty
            gst = taxable * (prod["GST_Pct"] / 100.0)
            total = taxable + gst
            self.b_vars["preview"].set(
                f"Available Stock: {int(prod['Stock_Qty'])} units  |  GST: {int(prod['GST_Pct'])}%
"
                f"Taxable: ₹{taxable:,.2f}  +  GST: ₹{gst:,.2f}  =  Grand Total: ₹{total:,.2f}"
            )
        except ValueError:
            self.b_vars["preview"].set("Enter a valid numeric quantity.")

    def generate_invoice(self):
        sel = self.b_vars["sku"].get()
        if sel not in self.sku_map:
            messagebox.showwarning("Select Product", "Please select a product from the dropdown.")
            return
        try:
            qty = int(self.b_vars["qty"].get())
            if qty <= 0:
                raise ValueError("Quantity must be greater than 0.")
            prod = self.sku_map[sel]
            taxable = round(prod["Selling_Price_INR"] * qty, 2)
            gst = round(taxable * (prod["GST_Pct"] / 100.0), 2)
            total = round(taxable + gst, 2)
            profit = round(taxable - (prod["Cost_Price_INR"] * qty), 2)
            inv_no = f"INV-{datetime.now().strftime('%y%m%d%H%M%S')}"
            inv_date = datetime.now().strftime("%Y-%m-%d")

            bill_tuple = (
                inv_no, inv_date, self.b_vars["cust"].get().strip() or "Walk-in Customer",
                self.b_vars["gstin"].get().strip() or "UNREGISTERED", self.b_vars["city"].get(),
                prod["SKU_ID"], prod["Product_Name"], prod["Category"], qty,
                prod["Selling_Price_INR"], taxable, int(prod["GST_Pct"]), gst, total, profit,
                self.b_vars["pay"].get()
            )
            self.db.create_invoice(bill_tuple, prod["SKU_ID"], qty)

            # Save printable receipt text file
            os.makedirs("invoices", exist_ok=True)
            receipt_path = os.path.join("invoices", f"{inv_no}.txt")
            with open(receipt_path, "w", encoding="utf-8") as rf:
                rf.write(f"TAX INVOICE: {inv_no}\nDate: {inv_date}\nCustomer: {bill_tuple[2]} (GSTIN: {bill_tuple[3]})\n")
                rf.write(f"Item: {prod['Product_Name']} x {qty} @ ₹{prod['Selling_Price_INR']:,.2f}\n")
                rf.write(f"Taxable: ₹{taxable:,.2f} | GST ({int(prod['GST_Pct'])}%): ₹{gst:,.2f} | Grand Total: ₹{total:,.2f}\n")

            self.refresh_all()
            messagebox.showinfo("Invoice Created", f"Invoice {inv_no} generated (₹{total:,.2f}) & saved to {receipt_path}")
        except Exception as e:
            messagebox.showerror("Billing Error", str(e))

    def refresh_stock_table(self):
        for i in self.stock_tree.get_children():
            self.stock_tree.delete(i)
        df = self.db.fetch_products(self.stock_search.get().strip())
        for _, r in df.iterrows():
            self.stock_tree.insert("", "end", values=(
                r["SKU_ID"], r["Product_Name"], r["Category"], r["Supplier"],
                f"₹{r['Cost_Price_INR']:,.0f}", f"₹{r['Selling_Price_INR']:,.0f}",
                f"{int(r['GST_Pct'])}%", int(r["Stock_Qty"]), int(r["Reorder_Level"])
            ))

    def refresh_all(self):
        self.refresh_stock_table()
        for i in self.bill_tree.get_children():
            self.bill_tree.delete(i)
        bills = self.db.fetch_invoices(100)
        for _, r in bills.iterrows():
            self.bill_tree.insert("", "end", values=(
                r["Invoice_No"], r["Invoice_Date"], r["Customer_Name"], r["Product_Name"],
                int(r["Quantity"]), f"₹{r['Taxable_Amount_INR']:,.0f}",
                f"₹{r['GST_Amount_INR']:,.0f}", f"₹{r['Grand_Total_INR']:,.0f}", r["Payment_Mode"]
            ))
        k = self.db.get_kpis()
        self.kpi_vars["skus"].set(f"{k['skus']}")
        self.kpi_vars["stock_val"].set(f"₹{k['stock_val']/1e5:.2f}L")
        self.kpi_vars["low_stock"].set(f"{k['low_stock']} SKUs")
        self.kpi_vars["billed"].set(f"₹{k['billed']/1e5:.2f}L")
        self.kpi_vars["profit"].set(f"₹{k['profit']/1e5:.2f}L")

    def show_low_stock(self):
        df = self.db.fetch_products()
        low = df[df["Stock_Qty"] <= df["Reorder_Level"]]
        win = tk.Toplevel(self.root)
        win.title("Low-Stock Reorder Alerts")
        win.geometry("660x300")
        t = ttk.Treeview(win, columns=("SKU", "Name", "Supplier", "Stock", "Reorder"), show="headings")
        for c, h in zip(("SKU", "Name", "Supplier", "Stock", "Reorder"),
                        ("SKU", "Product Name", "Supplier", "Current Stock", "Reorder Level")):
            t.heading(c, text=h)
            t.column(c, width=125, anchor="center")
        for _, r in low.iterrows():
            t.insert("", "end", values=(r["SKU_ID"], r["Product_Name"], r["Supplier"], int(r["Stock_Qty"]), int(r["Reorder_Level"])))
        t.pack(fill="both", expand=True, padx=12, pady=12)

if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryBillingApp(root)
    root.mainloop()
