-- The clean rows only. Everything after this step reads from here.
CREATE VIEW staging.sales AS SELECT invoice, stock_code, description, quantity, invoice_date, unit_price, quantity * unit_price AS revenue, customer_id, country, source_file FROM staging.checked_sales WHERE reject_reason IS NULL;
