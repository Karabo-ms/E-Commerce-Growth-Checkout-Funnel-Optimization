--- RFM Segmentation

WITH rfm_metrics AS (
    -- 1. Calculate raw Recency, Frequency, and Monetary values per customer
    SELECT 
        f.customer_id,
        DATEDIFF(day, CAST(MIN(f.created_at) AS DATE), CAST(MAX(f.created_at) AS DATE)) AS recency_days,
        COUNT(DISTINCT f.session_id) AS frequency,
        SUM(f.order_value_zar) AS monetary_zar
    FROM dbo.checkout_funnel f
    WHERE f.stage = '4_success'
    GROUP BY f.customer_id
),

rfm_scores AS (
    -- 2. Score each metric from 1 (lowest) to 5 (highest) using NTILE
    SELECT 
        customer_id,
        recency_days,
        frequency,
        monetary_zar,
        -- Fewer days since last purchase = Higher Recency score (5)
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        -- More orders = Higher Frequency score (5)
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        -- Higher ZAR spend = Higher Monetary score (5)
        NTILE(5) OVER (ORDER BY monetary_zar ASC) AS m_score
    FROM rfm_metrics
)

	-- 3. Assign business segments and join with cleaned customer contact details
	SELECT 
		c.customer_id,
		c.customer_name,
		c.city,
		c.phone_domestic,
		r.recency_days,
		r.frequency,
		r.monetary_zar,
		CONCAT(r.r_score, r.f_score, r.m_score) AS rfm_cell,
		CASE 
			WHEN r.r_score >= 3 AND r.f_score >= 3 AND r.m_score >= 4 THEN 'VIP'
			WHEN r.r_score >= 3 AND r.f_score >= 3 THEN 'Regular'
			WHEN r.r_score >= 4 AND r.f_score <= 2 THEN 'Repeat Buyer'
			WHEN r.r_score <= 2 AND r.f_score >= 3 THEN 'Slipping VIP'
			WHEN r.r_score <= 2 AND r.f_score <= 2 THEN 'Dormant'
			ELSE 'Cooling Off'
		END AS customer_segment
	FROM rfm_scores r
	INNER JOIN customers_cleaned c 
	ON r.customer_id = c.customer_id
	ORDER BY r.monetary_zar DESC;




/*	SELECT * FROM dbo.checkout_funnel;
	SELECT * FROM dbo.customers_cleaned;
*/

