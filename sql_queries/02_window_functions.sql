-- ============================================
-- SQL Query 2: Window Functions
-- Customer Engagement Rankings & Trends
-- ============================================

-- 1. Customer Revenue Ranking with ROW_NUMBER and RANK
SELECT 
    c.customer_id,
    c.company_name,
    c.industry,
    s.amount_usd AS mrr,
    ROW_NUMBER() OVER (ORDER BY s.amount_usd DESC) AS revenue_rank,
    RANK() OVER (PARTITION BY c.industry ORDER BY s.amount_usd DESC) AS industry_rank,
    ROUND(s.amount_usd * 100.0 / SUM(s.amount_usd) OVER(), 2) AS revenue_share_pct
FROM nimbus.customers c
JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id
WHERE s.status = 'active'
ORDER BY mrr DESC
LIMIT 25;

-- 2. Month-over-Month Revenue Growth with LAG
WITH monthly_revenue AS (
    SELECT 
        DATE_TRUNC('month', s.start_date) AS month,
        SUM(s.amount_usd) AS total_mrr,
        COUNT(DISTINCT s.customer_id) AS customers
    FROM nimbus.subscriptions s
    WHERE s.status = 'active'
    GROUP BY DATE_TRUNC('month', s.start_date)
)
SELECT 
    month,
    total_mrr,
    customers,
    LAG(total_mrr) OVER (ORDER BY month) AS prev_month_mrr,
    total_mrr - LAG(total_mrr) OVER (ORDER BY month) AS mrr_change,
    ROUND(100.0 * (total_mrr - LAG(total_mrr) OVER (ORDER BY month)) 
          / NULLIF(LAG(total_mrr) OVER (ORDER BY month), 0), 2) AS growth_pct
FROM monthly_revenue
ORDER BY month DESC
LIMIT 12;

-- 3. Customer Segmentation with NTILE (Quartiles)
SELECT 
    c.customer_id,
    c.company_name,
    s.amount_usd AS mrr,
    NTILE(4) OVER (ORDER BY s.amount_usd DESC) AS revenue_quartile,
    CASE NTILE(4) OVER (ORDER BY s.amount_usd DESC)
        WHEN 1 THEN 'Top 25% - VIP'
        WHEN 2 THEN 'High Value'
        WHEN 3 THEN 'Mid Value'
        WHEN 4 THEN 'Growth Potential'
    END AS segment
FROM nimbus.customers c
JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id
WHERE s.status = 'active'
ORDER BY mrr DESC;

-- 4. Running Total Revenue by Industry
SELECT 
    c.industry,
    c.company_name,
    s.amount_usd AS mrr,
    SUM(s.amount_usd) OVER (
        PARTITION BY c.industry 
        ORDER BY s.amount_usd DESC
    ) AS running_total,
    ROUND(100.0 * SUM(s.amount_usd) OVER (
        PARTITION BY c.industry 
        ORDER BY s.amount_usd DESC
    ) / SUM(s.amount_usd) OVER (PARTITION BY c.industry), 2) AS cumulative_pct
FROM nimbus.customers c
JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id
WHERE s.status = 'active'
ORDER BY c.industry, mrr DESC;

-- 5. Days Since Last Activity with LEAD/LAG
WITH activity_gaps AS (
    SELECT 
        customer_id,
        event_date,
        LAG(event_date) OVER (PARTITION BY customer_id ORDER BY event_date) AS prev_activity,
        LEAD(event_date) OVER (PARTITION BY customer_id ORDER BY event_date) AS next_activity
    FROM nimbus.daily_usage
)
SELECT 
    customer_id,
    MAX(event_date) AS last_activity,
    CURRENT_DATE - MAX(event_date) AS days_inactive,
    AVG(event_date - prev_activity) AS avg_days_between_activity
FROM activity_gaps
GROUP BY customer_id
HAVING MAX(event_date) < CURRENT_DATE - INTERVAL '7 days'
ORDER BY days_inactive DESC
LIMIT 20;

-- 6. First and Last Value per Customer
SELECT DISTINCT
    c.customer_id,
    c.company_name,
    FIRST_VALUE(p.plan_name) OVER (
        PARTITION BY c.customer_id 
        ORDER BY s.start_date
    ) AS first_plan,
    LAST_VALUE(p.plan_name) OVER (
        PARTITION BY c.customer_id 
        ORDER BY s.start_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) AS current_plan,
    COUNT(*) OVER (PARTITION BY c.customer_id) AS plan_changes
FROM nimbus.customers c
JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id
JOIN nimbus.plans p ON s.plan_id = p.plan_id
ORDER BY plan_changes DESC, c.customer_id
LIMIT 20;
