-- ============================================
-- SQL Query 4: Time Series Analysis
-- Growth Metrics & Trends
-- ============================================

-- 1. Daily Active Users (DAU) Trend
SELECT 
    event_date,
    COUNT(DISTINCT customer_id) AS dau,
    SUM(active_users) AS total_active_users,
    SUM(api_calls) AS total_api_calls,
    ROUND(AVG(api_calls), 0) AS avg_api_calls_per_customer
FROM nimbus.daily_usage
WHERE event_date >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY event_date
ORDER BY event_date;

-- 2. Monthly Recurring Revenue (MRR) Trend with Growth Rate
WITH monthly_mrr AS (
    SELECT 
        DATE_TRUNC('month', s.start_date) AS month,
        SUM(s.amount_usd) AS mrr,
        COUNT(DISTINCT s.customer_id) AS customers
    FROM nimbus.subscriptions s
    WHERE s.status = 'active'
    GROUP BY DATE_TRUNC('month', s.start_date)
)
SELECT 
    month,
    mrr,
    customers,
    mrr - LAG(mrr) OVER (ORDER BY month) AS mrr_change,
    ROUND(100.0 * (mrr - LAG(mrr) OVER (ORDER BY month)) / NULLIF(LAG(mrr) OVER (ORDER BY month), 0), 2) AS mom_growth_pct,
    SUM(mrr) OVER (ORDER BY month) AS cumulative_mrr
FROM monthly_mrr
ORDER BY month DESC;

-- 3. Weekly Signup Trends with Moving Average
WITH weekly_signups AS (
    SELECT 
        DATE_TRUNC('week', signup_date) AS week,
        COUNT(*) AS signups,
        SUM(CASE WHEN is_active THEN 1 ELSE 0 END) AS retained
    FROM nimbus.customers
    GROUP BY DATE_TRUNC('week', signup_date)
)
SELECT 
    week,
    signups,
    retained,
    ROUND(100.0 * retained / NULLIF(signups, 0), 1) AS retention_rate,
    ROUND(AVG(signups) OVER (ORDER BY week ROWS BETWEEN 3 PRECEDING AND CURRENT ROW), 1) AS signups_4wk_avg,
    ROUND(AVG(retained) OVER (ORDER BY week ROWS BETWEEN 3 PRECEDING AND CURRENT ROW), 1) AS retained_4wk_avg
FROM weekly_signups
ORDER BY week DESC
LIMIT 26;

-- 4. Hour-of-Day Activity Pattern
SELECT 
    EXTRACT(HOUR FROM created_at) AS hour_of_day,
    EXTRACT(DOW FROM created_at) AS day_of_week,
    COUNT(*) AS activity_count,
    COUNT(DISTINCT customer_id) AS unique_customers
FROM nimbus.support_tickets
GROUP BY EXTRACT(HOUR FROM created_at), EXTRACT(DOW FROM created_at)
ORDER BY day_of_week, hour_of_day;

-- 5. Churn Analysis Over Time
WITH monthly_churn AS (
    SELECT 
        DATE_TRUNC('month', churned_at) AS churn_month,
        COUNT(*) AS churned_customers,
        SUM(s.amount_usd) AS churned_mrr
    FROM nimbus.customers c
    LEFT JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id
    WHERE c.churned_at IS NOT NULL
    GROUP BY DATE_TRUNC('month', churned_at)
),
monthly_totals AS (
    SELECT 
        DATE_TRUNC('month', signup_date) AS month,
        COUNT(*) AS total_customers
    FROM nimbus.customers
    GROUP BY DATE_TRUNC('month', signup_date)
)
SELECT 
    mc.churn_month,
    mc.churned_customers,
    mc.churned_mrr,
    mt.total_customers AS customers_that_month,
    ROUND(100.0 * mc.churned_customers / NULLIF(mt.total_customers, 0), 2) AS churn_rate
FROM monthly_churn mc
LEFT JOIN monthly_totals mt ON mc.churn_month = mt.month
ORDER BY mc.churn_month DESC
LIMIT 12;

-- 6. Revenue Forecasting (Simple Linear Projection)
WITH monthly_data AS (
    SELECT 
        DATE_TRUNC('month', s.start_date) AS month,
        SUM(s.amount_usd) AS mrr,
        ROW_NUMBER() OVER (ORDER BY DATE_TRUNC('month', s.start_date)) AS month_num
    FROM nimbus.subscriptions s
    WHERE s.status = 'active'
    GROUP BY DATE_TRUNC('month', s.start_date)
),
regression AS (
    SELECT 
        AVG(month_num) AS avg_x,
        AVG(mrr) AS avg_y,
        SUM((month_num - AVG(month_num) OVER()) * (mrr - AVG(mrr) OVER())) / 
            NULLIF(SUM((month_num - AVG(month_num) OVER()) * (month_num - AVG(month_num) OVER())), 0) AS slope
    FROM monthly_data
)
SELECT 
    md.month,
    md.mrr AS actual_mrr,
    ROUND(r.avg_y + r.slope * (md.month_num - r.avg_x), 2) AS trend_mrr,
    ROUND(r.slope, 2) AS monthly_growth_trend
FROM monthly_data md
CROSS JOIN regression r
ORDER BY md.month DESC
LIMIT 12;

-- 7. Year-over-Year Comparison
SELECT 
    DATE_TRUNC('month', event_date) AS month,
    EXTRACT(YEAR FROM event_date) AS year,
    COUNT(DISTINCT customer_id) AS active_customers,
    SUM(api_calls) AS total_api_calls
FROM nimbus.daily_usage
GROUP BY DATE_TRUNC('month', event_date), EXTRACT(YEAR FROM event_date)
ORDER BY month DESC;
