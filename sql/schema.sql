-- Logical star schema. The Python ETL creates these tables in SQLite for local practice.
CREATE TABLE dim_date (
  date_id INTEGER PRIMARY KEY,
  order_date DATE NOT NULL,
  order_year INTEGER NOT NULL,
  order_month INTEGER NOT NULL
);
CREATE TABLE dim_customer (
  customer_id VARCHAR(20) PRIMARY KEY,
  customer_name VARCHAR(120)
);
CREATE TABLE dim_product (
  product_id VARCHAR(20) PRIMARY KEY,
  product_name VARCHAR(120),
  category VARCHAR(60)
);
CREATE TABLE fact_sales (
  order_id VARCHAR(30) PRIMARY KEY,
  order_date DATE NOT NULL,
  customer_id VARCHAR(20),
  product_id VARCHAR(20),
  quantity INTEGER NOT NULL,
  unit_price DECIMAL(12,2) NOT NULL,
  discount DECIMAL(5,4),
  gross_amount DECIMAL(14,2),
  net_amount DECIMAL(14,2),
  payment_method VARCHAR(30),
  region VARCHAR(60),
  date_id INTEGER
);
