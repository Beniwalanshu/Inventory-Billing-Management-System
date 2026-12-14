-- MySQL 8.0+ Schema & Analytical Queries for Inventory & GST Billing System

CREATE DATABASE IF NOT EXISTS inventory_billing_db;
USE inventory_billing_db;

DROP TABLE IF EXISTS invoices;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    SKU_ID VARCHAR(15) PRIMARY KEY,
    Product_Name VARCHAR(120) NOT NULL,
    Category VARCHAR(50) NOT NULL,
    Supplier VARCHAR(80),
    Cost_Price_INR DECIMAL(10,2) NOT NULL,
    Selling_Price_INR DECIMAL(10,2) NOT NULL,
    GST_Pct INT NOT NULL,
    Stock_Qty INT NOT NULL CHECK (Stock_Qty >= 0),
    Reorder_Level INT NOT NULL DEFAULT 10
);

CREATE TABLE invoices (
    Invoice_No VARCHAR(20) PRIMARY KEY,
    Invoice_Date DATE NOT NULL,
    Customer_Name VARCHAR(100) NOT NULL,
    Customer_GSTIN VARCHAR(20),
    City VARCHAR(50),
    SKU_ID VARCHAR(15),
    Product_Name VARCHAR(120),
    Category VARCHAR(50),
    Quantity INT NOT NULL,
    Unit_Price_INR DECIMAL(10,2) NOT NULL,
    Taxable_Amount_INR DECIMAL(12,2) NOT NULL,
    GST_Pct INT NOT NULL,
    GST_Amount_INR DECIMAL(12,2) NOT NULL,
    Grand_Total_INR DECIMAL(12,2) NOT NULL,
    Net_Profit_INR DECIMAL(12,2) NOT NULL,
    Payment_Mode VARCHAR(30),
    FOREIGN KEY (SKU_ID) REFERENCES products(SKU_ID)
);

-- 1. Low-Stock Alert Report (Items at or below Reorder Level)
SELECT 
    SKU_ID, Product_Name, Category, Supplier, Stock_Qty, Reorder_Level,
    (Reorder_Level * 2 - Stock_Qty) AS Suggested_Restock_Qty
FROM products
WHERE Stock_Qty <= Reorder_Level
ORDER BY Stock_Qty ASC;

-- 2. Category-wise Revenue, GST Collected & Net Profit
SELECT 
    Category,
    COUNT(Invoice_No) AS Total_Invoices,
    SUM(Quantity) AS Units_Sold,
    ROUND(SUM(Taxable_Amount_INR), 2) AS Taxable_Revenue_INR,
    ROUND(SUM(GST_Amount_INR), 2) AS Total_GST_INR,
    ROUND(SUM(Grand_Total_INR), 2) AS Gross_Billed_INR,
    ROUND(SUM(Net_Profit_INR), 2) AS Net_Profit_INR
FROM invoices
GROUP BY Category
ORDER BY Gross_Billed_INR DESC;

-- 3. Top B2B & Retail Clients by Billing Volume
SELECT 
    Customer_Name, Customer_GSTIN, City,
    COUNT(Invoice_No) AS Invoice_Count,
    ROUND(SUM(Grand_Total_INR), 2) AS Total_Billed_INR
FROM invoices
GROUP BY Customer_Name, Customer_GSTIN, City
ORDER BY Total_Billed_INR DESC;
