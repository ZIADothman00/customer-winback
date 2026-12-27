-- The call list for one Monday. It only reads orders BEFORE that date, so it never sees the future.
CREATE FUNCTION mart.winback_list_for(list_date DATE) RETURNS TABLE (customer_id INT, country TEXT, last_order DATE, days_since INT, usual_gap INT, revenue_at_risk NUMERIC) LANGUAGE sql STABLE AS $$
WITH days AS (SELECT o.customer_id, o.date_key, SUM(o.revenue) AS revenue, o.date_key - LAG(o.date_key) OVER (PARTITION BY o.customer_id ORDER BY o.date_key) AS gap FROM core.fact_orders o WHERE o.date_key < list_date GROUP BY o.customer_id, o.date_key),
customers AS (SELECT d.customer_id, COUNT(*) AS order_days, MAX(d.date_key) AS last_order, list_date - MAX(d.date_key) AS days_since, PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY d.gap) AS usual_gap, SUM(d.revenue) FILTER (WHERE d.date_key >= list_date - INTERVAL '1 year') AS revenue_at_risk FROM days d GROUP BY d.customer_id),
key_customers AS (SELECT * FROM customers WHERE revenue_at_risk IS NOT NULL ORDER BY revenue_at_risk DESC LIMIT 100)
SELECT k.customer_id, c.country, k.last_order, k.days_since, ROUND(k.usual_gap)::INT, k.revenue_at_risk FROM key_customers k JOIN core.dim_customer c ON c.customer_id = k.customer_id WHERE k.order_days >= 3 AND k.days_since > 2 * k.usual_gap AND k.days_since BETWEEN 30 AND 180 ORDER BY k.revenue_at_risk DESC
$$;
