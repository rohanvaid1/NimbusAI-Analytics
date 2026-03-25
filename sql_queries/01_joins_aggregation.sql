-- ============================================
-- SQL Query 1: JOINs and Aggregation
-- Revenue & Customer Distribution by Plan Tier
-- ============================================

-- 1. Revenue by Plan Tier with Customer Count
SELECT 
    p.plan_tier,
    p.plan_name,
    COUNT(DISTINCT s.customer_id) AS customer_count,
    SUM(s.amount_usd) AS total_revenue,
    ROUND(AVG(s.amount_usd), 2) AS avg_revenue_per_subscription,
    ROUND(SUM(s.amount_usd) * 100.0 / SUM(SUM(s.amount_usd)) OVER(), 2) AS revenue_percentage
FROM nimbus.subscriptions s
JOIN nimbus.plans p ON s.plan_id = p.plan_id
WHERE s.status = 'active'
GROUP BY p.plan_tier, p.plan_name
ORDER BY total_revenue DESC;

-- 2. Customer Distribution by Industry and Plan
SELECT 
    c.industry,
    p.plan_tier,
    COUNT(*) AS customer_count,
    SUM(s.amount_usd) AS total_mrr,
    ROUND(AVG(c.nps_score), 1) AS avg_nps
FROM nimbus.customers c
JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id
JOIN nimbus.plans p ON s.plan_id = p.plan_id
WHERE c.is_active = TRUE AND s.status = 'active'
GROUP BY c.industry, p.plan_tier
ORDER BY c.industry, total_mrr DESC;

-- 3. Geographic Revenue Distribution
SELECT 
    c.country_name,
    c.country_code,
    COUNT(DISTINCT c.customer_id) AS customers,
    COUNT(DISTINCT tm.member_id) AS total_users,
    SUM(s.amount_usd) AS total_mrr,
    ROUND(AVG(s.amount_usd), 2) AS avg_mrr_per_customer
FROM nimbus.customers c
JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id
LEFT JOIN nimbus.team_members tm ON c.customer_id = tm.customer_id
WHERE s.status = 'active'
GROUP BY c.country_name, c.country_code
HAVING COUNT(DISTINCT c.customer_id) >= 5
ORDER BY total_mrr DESC
LIMIT 15;

-- 4. Signup Source Performance Analysis
SELECT 
    c.signup_source,
    COUNT(*) AS total_signups,
    SUM(CASE WHEN c.is_active THEN 1 ELSE 0 END) AS active_customers,
    ROUND(100.0 * SUM(CASE WHEN c.is_active THEN 1 ELSE 0 END) / COUNT(*), 1) AS retention_rate,
    SUM(s.amount_usd) AS total_revenue,
    ROUND(AVG(s.amount_usd), 2) AS avg_revenue
FROM nimbus.customers c
LEFT JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id AND s.status = 'active'
GROUP BY c.signup_source
ORDER BY total_revenue DESC;

-- 5. Monthly Revenue by Plan (Last 12 Months)
SELECT 
    DATE_TRUNC('month', s.start_date) AS month,
    p.plan_tier,
    COUNT(*) AS new_subscriptions,
    SUM(s.amount_usd) AS mrr_added
FROM nimbus.subscriptions s
JOIN nimbus.plans p ON s.plan_id = p.plan_id
WHERE s.start_date >= CURRENT_DATE - INTERVAL '12 months'
GROUP BY DATE_TRUNC('month', s.start_date), p.plan_tier
ORDER BY month DESC, p.plan_tier;
