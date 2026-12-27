-- A few customers appear with two countries: keep the most recent one.
INSERT INTO core.dim_customer SELECT customer_id, (ARRAY_AGG(country ORDER BY invoice_date DESC))[1], MIN(invoice_date)::DATE FROM staging.sales GROUP BY customer_id;
INSERT INTO core.dim_date SELECT d::DATE, DATE_TRUNC('week', d)::DATE, TO_CHAR(d, 'FMMonth'), EXTRACT(YEAR FROM d)::INT FROM GENERATE_SERIES('2009-11-30'::DATE, '2011-12-31'::DATE, INTERVAL '1 day') d;
INSERT INTO core.fact_orders SELECT invoice, MIN(customer_id), MIN(invoice_date)::DATE, COUNT(DISTINCT stock_code), SUM(revenue) FROM staging.sales GROUP BY invoice;
