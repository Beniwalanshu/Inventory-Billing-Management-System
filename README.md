# Inventory & GST Billing Management System

Desktop **Python (Tkinter) + SQL (SQLite / MySQL)** Inventory Control and **GST Tax Invoice Billing** application tracking **25 product SKUs**, **₹25.97 Lakhs live stock valuation**, automated reorder alerts, and **1,200 GST-compliant invoices** worth **₹4.93 Crore**.

---

## Executive Inventory & Billing Summary

| Metric | Value | Operational Insight |
| :--- | :--- | :--- |
| **Total Gross Billed (incl. GST)** | **₹49,315,818 (₹4.93 Cr)** | Across 1,200 B2B & retail invoices in FY 2025 |
| **Taxable Revenue & GST** | **₹418.37L + ₹74.79L GST** | Automated 12% & 18% slab tax computation |
| **Net Profit Generated** | **₹10,390,867 (₹103.91 L)** | Strong margin contribution from Electronics & Furniture |
| **Active Stock Valuation** | **₹2,597,470 (₹25.97 L)** | Tracked across 25 SKUs and 7 wholesale suppliers |
| **Low-Stock Reorder Alerts** | **5 SKUs Flagged** | Automatic threshold monitoring (`Stock_Qty <= Reorder_Level`) |

---

## Visual Analytics & Operational Reporting

### 1. Gross Billed Revenue vs. Net Profit by Category
![Category Billing and Profit](images/category_billing_profit.png)

### 2. Inventory Valuation & Stock Health Status
![Inventory Valuation and Health](images/inventory_valuation_health.png)

### 3. Top B2B & Retail Accounts by Billing Volume
![Top Billed Customers](images/top_billed_customers.png)

### 4. Monthly GST Billing Trend & Payment Method Share
![Monthly Billing and Payments](images/monthly_billing_and_payments.png)

---

## Application Features (`app.py`)

* **Real-Time GST Billing & POS Tab:** Select product SKU and quantity to auto-compute taxable value, 12%/18% GST, and grand total; generating an invoice automatically deducts stock and saves a printable `.txt` tax receipt inside `invoices/`.
* **Inventory Stock Master Tab:** Searchable catalog displaying supplier details, cost price, selling price, GST slab, current stock, and reorder levels.
* **One-Click Low-Stock Alert Window:** Lists all SKUs at or below reorder threshold for immediate procurement.
* **Dual SQL Database Support:** Pre-populated SQLite database (`data/inventory_billing.db`) for instant execution + MySQL 8.0 DDL & queries (`sql/mysql_inventory_billing.sql`).

---

## Project Structure

```text
Inventory-Billing-Management-System/
├── analytics/
│   └── inventory_billing_report.py        # CLI inventory valuation & billing summary script
├── data/
│   ├── product_inventory.csv              # 25 SKU master inventory dataset
│   ├── billing_invoices.csv               # 1,200 historical GST invoices dataset
│   └── inventory_billing.db               # Pre-populated SQLite database for Tkinter GUI
├── images/
│   ├── category_billing_profit.png        # Category revenue & net profit chart
│   ├── inventory_valuation_health.png     # Stock valuation & reorder health chart
│   ├── top_billed_customers.png           # Top B2B & retail client leaderboard
│   └── monthly_billing_and_payments.png   # Monthly billing trend & payment split
├── invoices/                              # Auto-generated printable tax invoice receipts
├── sql/
│   └── mysql_inventory_billing.sql        # MySQL schema & analytical queries
├── app.py                                 # Tkinter desktop GUI (POS Billing + Stock Master)
├── database.py                            # Modular database & stock transaction handler
└── README.md                              # Project documentation & visual insights
```

---

## How to Run Locally

1. **Launch the Tkinter Desktop POS & Inventory App:**
   ```bash
   python app.py
   ```
2. **Run the Command-Line Inventory & Billing Report:**
   ```bash
   python analytics/inventory_billing_report.py
   ```
3. **Run MySQL Queries (Optional):**
   Import `sql/mysql_inventory_billing.sql` into MySQL Workbench and load the CSVs from `data/`.
