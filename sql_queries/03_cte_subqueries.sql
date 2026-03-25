-- ============================================
-- SQL Query 3: CTEs and Subqueries
-- Customer Health Score & Risk Assessment
-- ============================================

-- 1. Customer Health Score Calculation (Multi-CTE)
WITH usage_metrics AS (
    SELECT 
        customer_id,
        COUNT(*) AS total_sessions,
        SUM(api_calls) AS total_api_calls,
        AVG(api_calls) AS avg_daily_api_calls,
        MAX(event_date) AS last_active_date
    FROM nimbus.daily_usage
    WHERE event_date >= CURRENT_DATE - INTERVAL '30 days'
    GROUP BY customer_id
),
revenue_metrics AS (
    SELECT 
        s.customer_id,
        s.amount_usd AS mrr,
        p.plan_tier,
        EXTRACT(DAYS FROM (CURRENT_DATE - s.start_date)) AS subscription_age_days
    FROM nimbus.subscriptions s
    JOIN nimbus.plans p ON s.plan_id = p.plan_id
    WHERE s.status = 'active'
),
support_metrics AS (
    SELECT 
        customer_id,
        COUNT(*) AS ticket_count,
        AVG(CASE WHEN satisfaction_score IS NOT NULL THEN satisfaction_score END) AS avg_satisfaction
    FROM nimbus.support_tickets
    WHERE created_at >= CURRENT_DATE - INTERVAL '90 days'
    GROUP BY customer_id
),
health_scores AS (
    SELECT 
        c.customer_id,
        c.company_name,
        c.industry,
        rm.mrr,
        rm.plan_tier,
        -- Usage Score (0-40 points)
        LEAST(40, COALESCE(um.total_sessions, 0) * 2) AS usage_score,
        -- Engagement Score (0-30 points)
        CASE 
            WHEN um.last_active_date >= CURRENT_DATE - INTERVAL '7 days' THEN 30
            WHEN um.last_active_date >= CURRENT_DATE - INTERVAL '14 days' THEN 20
            WHEN um.last_active_date >= CURRENT_DATE - INTERVAL '30 days' THEN 10
            ELSE 0
        END AS engagement_score,
        -- Support Score (0-30 points)
        CASE 
            WHEN sm.avg_satisfaction >= 4 THEN 30
            WHEN sm.avg_satisfaction >= 3 THEN 20
            WHEN sm.avg_satisfaction >= 2 THEN 10
            WHEN sm.ticket_count > 5 THEN 5
            ELSE 15 -- No tickets = neutral
        END AS support_score
    FROM nimbus.customers c
    JOIN revenue_metrics rm ON c.customer_id = rm.customer_id
    LEFT JOIN usage_metrics um ON c.customer_id = um.customer_id
    LEFT JOIN support_metrics sm ON c.customer_id = sm.customer_id
    WHERE c.is_active = TRUE
)
SELECT 
    customer_id,
    company_name,
    industry,
    mrr,
    plan_tier,
    usage_score,
    engagement_score,
    support_score,
    (usage_score + engagement_score + support_score) AS health_score,
    CASE 
        WHEN (usage_score + engagement_score + support_score) >= 80 THEN 'Healthy'
        WHEN (usage_score + engagement_score + support_score) >= 50 THEN 'At Risk'
        ELSE 'Critical'
    END AS health_status
FROM health_scores
ORDER BY health_score DESC;

-- 2. Churn Risk Prediction using Subqueries
SELECT 
    c.customer_id,
    c.company_name,
    c.industry,
    s.amount_usd AS mrr,
    (SELECT MAX(event_date) FROM nimbus.daily_usage du WHERE du.customer_id = c.customer_id) AS last_activity,
    CURRENT_DATE - (SELECT MAX(event_date) FROM nimbus.daily_usage du WHERE du.customer_id = c.customer_id) AS days_inactive,
    (SELECT COUNT(*) FROM nimbus.support_tickets st 
     WHERE st.customer_id = c.customer_id 
     AND st.created_at >= CURRENT_DATE - INTERVAL '30 days') AS recent_tickets,
    CASE 
        WHEN CURRENT_DATE - (SELECT MAX(event_date) FROM nimbus.daily_usage du WHERE du.customer_id = c.customer_id) > 30 THEN 'High Risk'
        WHEN (SELECT COUNT(*) FROM nimbus.support_tickets st WHERE st.customer_id = c.customer_id AND st.created_at >= CURRENT_DATE - INTERVAL '30 days') > 3 THEN 'Medium Risk'
        ELSE 'Low Risk'
    END AS churn_risk
FROM nimbus.customers c
JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id
WHERE c.is_active = TRUE AND s.status = 'active'
ORDER BY days_inactive DESC NULLS LAST
LIMIT 50;

-- 3. Cohort Analysis with Recursive CTE
WITH RECURSIVE months AS (
    SELECT DATE_TRUNC('month', MIN(signup_date)) AS month
    FROM nimbus.customers
    UNION ALL
    SELECT month + INTERVAL '1 month'
    FROM months
    WHERE month < DATE_TRUNC('month', CURRENT_DATE)
),
cohorts AS (
    SELECT 
        DATE_TRUNC('month', signup_date) AS cohort_month,
        customer_id
    FROM nimbus.customers
),
retention AS (
    SELECT 
        co.cohort_month,
        m.month AS activity_month,
        EXTRACT(MONTH FROM AGE(m.month, co.cohort_month)) AS months_since_signup,
        COUNT(DISTINCT CASE WHEN du.customer_id IS NOT NULL THEN co.customer_id END) AS active_customers
    FROM cohorts co
    CROSS JOIN months m
    LEFT JOIN nimbus.daily_usage du ON co.customer_id = du.customer_id 
        AND DATE_TRUNC('month', du.event_date) = m.month
    WHERE m.month >= co.cohort_month
    GROUP BY co.cohort_month, m.month
)
SELECT 
    cohort_month,
    months_since_signup,
    active_customers,
    FIRST_VALUE(active_customers) OVER (PARTITION BY cohort_month ORDER BY months_since_signup) AS cohort_size,
    ROUND(100.0 * active_customers / NULLIF(FIRST_VALUE(active_customers) OVER (PARTITION BY cohort_month ORDER BY months_since_signup), 0), 1) AS retention_rate
FROM retention
WHERE months_since_signup <= 12
ORDER BY cohort_month DESC, months_since_signup;

-- 4. Revenue at Risk (Customers likely to churn)
WITH at_risk_customers AS (
    SELECT 
        c.customer_id,
        c.company_name,
        s.amount_usd AS mrr
    FROM nimbus.customers c
    JOIN nimbus.subscriptions s ON c.customer_id = s.customer_id
    WHERE c.is_active = TRUE 
    AND s.status = 'active'
    AND c.customer_id IN (
        SELECT customer_id 
        FROM nimbus.daily_usage 
        GROUP BY customer_id
        HAVING MAX(event_date) < CURRENT_DATE - INTERVAL '14 days'
    )
)
SELECT 
    COUNT(*) AS at_risk_customers,
    SUM(mrr) AS revenue_at_risk,
    ROUND(AVG(mrr), 2) AS avg_at_risk_mrr,
    (SELECT SUM(amount_usd) FROM nimbus.subscriptions WHERE status = 'active') AS total_mrr,
    ROUND(100.0 * SUM(mrr) / (SELECT SUM(amount_usd) FROM nimbus.subscriptions WHERE status = 'active'), 2) AS pct_revenue_at_risk
FROM at_risk_customers;
