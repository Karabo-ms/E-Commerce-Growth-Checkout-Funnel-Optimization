--- 1. The Checkout Conversion Funnel
---    Where are we losing the most money and customers during checkout?

WITH checkouts AS (
	SELECT
		stage,
		COUNT(DISTINCT session_id) AS unique_sessions
	FROM dbo.checkout_funnel
	GROUP BY stage
)
SELECT
	stage,
	unique_sessions,
	LAG(unique_sessions, 1) OVER (ORDER BY stage) AS previous_stage_sessions,
	ROUND(100.0 * unique_sessions / FIRST_vALUE(unique_sessions) OVER (ORDER BY stage),2) AS percent_of_total_funnel
FROM checkouts
ORDER BY stage;



--- 2. Payment Gateway Failure & Revenue Leakage Audit
---    Which local payment gateway is failing us, and how much ZAR are we losing to failed transactions?

SELECT
	payment_gateway,
	failure_reason,
	COUNT(*) AS lost_revenue_zar,
	SUM(order_value_zar) AS avg_failed_order_value_zar
FROM dbo.checkout_funnel
GROUP BY payment_gateway, failure_reason
ORDER BY lost_revenue_zar DESC;



--- 3. Regional Sales Performance (for Power BI Mapping)
---    Which South African cities yield the highest average order value (AOV), and where should we focus localized marketing?

SELECT 
	c.city,
	COUNT(DISTINCT f.session_id) AS successful_orders,
	SUM(f.order_value_zar) AS total_revenue_zar,
	ROUND(AVG(f.order_value_zar), 2) AS avg_order_value_zar
FROM dbo.checkout_funnel f
INNER JOIN dbo.customers_cleaned c
ON c.customer_id = f.customer_id
WHERE f.stage = '4_success'
GROUP BY c.city
ORDER BY total_revenue_zar DESC;



/*	SELECT * FROM dbo.checkout_funnel;
	SELECT * FROM dbo.customers_cleaned;
*/


