CREATE TABLE core.dim_customer (customer_id INT PRIMARY KEY, country TEXT NOT NULL, first_order_date DATE NOT NULL);
CREATE TABLE core.dim_date (date_key DATE PRIMARY KEY, week_start DATE NOT NULL, month_name TEXT NOT NULL, year INT NOT NULL);
-- Grain: one row per invoice, because the question is about customers and dates, not products.
CREATE TABLE core.fact_orders (invoice TEXT PRIMARY KEY, customer_id INT NOT NULL REFERENCES core.dim_customer (customer_id), date_key DATE NOT NULL REFERENCES core.dim_date (date_key), product_count INT NOT NULL, revenue NUMERIC(12,2) NOT NULL);
