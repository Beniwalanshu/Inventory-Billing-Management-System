import pandas as pd

inv = pd.read_csv("data/product_inventory.csv")
bills = pd.read_csv("data/billing_invoices.csv")

print("=== INVENTORY & BILLING EXECUTIVE REPORT ===")
stock_val = (inv["Cost_Price_INR"] * inv["Stock_Qty"]).sum()
low_stock = inv[inv["Stock_Qty"] <= inv["Reorder_Level"]]
print(f"Total SKUs Tracked      : {len(inv)}")
print(f"Current Stock Value     : ₹{stock_val:,.2f}")
print(f"Low-Stock SKUs          : {len(low_stock)}")
print(f"Total Invoices Billed   : {len(bills):,}")
print(f"Taxable Revenue         : ₹{bills['Taxable_Amount_INR'].sum():,.2f}")
print(f"Total GST Collected     : ₹{bills['GST_Amount_INR'].sum():,.2f}")
print(f"Gross Billed (incl GST) : ₹{bills['Grand_Total_INR'].sum():,.2f}")
print(f"Net Profit Earned       : ₹{bills['Net_Profit_INR'].sum():,.2f}")

print("\n=== CATEGORY BILLING & PROFIT SUMMARY ===")
cat_sum = bills.groupby("Category").agg(
    Invoices=("Invoice_No", "count"),
    Units=("Quantity", "sum"),
    Gross_Billed=("Grand_Total_INR", "sum"),
    GST_Collected=("GST_Amount_INR", "sum"),
    Net_Profit=("Net_Profit_INR", "sum")
).sort_values("Gross_Billed", ascending=False)
print(cat_sum.round(2))

print("\n=== LOW-STOCK REORDER ITEMS ===")
print(low_stock[["SKU_ID", "Product_Name", "Stock_Qty", "Reorder_Level"]].to_string(index=False))
