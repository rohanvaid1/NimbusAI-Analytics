-- ============================================
-- SQL Query 5: Duplicate Detection & Data Quality
-- Data Integrity Checks
-- ============================================

-- 1. Detect Duplicate Customer Entries (by email)
SELECT 
    contact_email,
    COUNT(*) AS duplicate_count,
    ARRAY_AGG(customer_id ORDER BY signup_date) AS customer_ids,
    ARRAY_AGG(company_name ORDER BY signup_date) AS company_names,
    MIN(signup_date) AS first_signup,
    MAX(signup_date) AS last_signup
FROM nimbus.customers
WHERE contact_email IS NOT NULL
GROUP BY contact_email
HAVING COUNT(*) > 1
ORDER BY duplicate_count DESC;

-- 2. Detect Duplicate Company Names (fuzzy match)
SELECT 
    c1.customer_id AS id1,
    c1.company_name AS name1,
    c2.customer_id AS id2,
    c2.company_name AS name2,
    SIMILARITY(LOWER(c1.company_name), LOWER(c2.company_name)) AS similarity_score
FROM nimbus.customers c1
JOIN nimbus.customers c2 ON c1.customer_id < c2.customer_id
WHERE SIMILARITY(LOWER(c1.company_name), LOWER(c2.company_name)) > 0.7
ORDER BY similarity_score DESC
LIMIT 50;

-- 3. Orphan Records Check (Subscriptions without Customers)
SELECT 
    s.subscription_id,
    s.customer_id,
    s.plan_id,
    s.amount_usd,
    s.status
FROM nimbus.subscriptions s
LEFT JOIN nimbus.customers c ON s.customer_id = c.customer_id
WHERE c.customer_id IS NULL;

-- 4. Data Completeness Report
SELECT 
    'customers' AS table_name,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN contact_email IS NULL THEN 1 ELSE 0 END) AS null_email,
    SUM(CASE WHEN industry IS NULL THEN 1 ELSE 0 END) AS null_industry,
    SUM(CASE WHEN country_code IS NULL THEN 1 ELSE 0 END) AS null_country,
    SUM(CASE WHEN nps_score IS NULL THEN 1 ELSE 0 END) AS null_nps,
    ROUND(100.0 * SUM(CASE WHEN nps_score IS NOT NULL THEN 1 ELSE 0 END) / COUNT(*), 1) AS nps_coverage_pct
FROM nimbus.customers
UNION ALL
SELECT 
    'subscriptions' AS table_name,
    COUNT(*) AS total_rows,
    SUM(CASE WHEN amount_usd IS NULL THEN 1 ELSE 0 END) AS null_amount,
    SUM(CASE WHEN status IS NULL THEN 1 ELSE 0 END) AS null_status,
    SUM(CASE WHEN start_date IS NULL THEN 1 ELSE 0 END) AS null_start_date,
    0 AS null_placeholder,
    100.0 AS coverage_pct
FROM nimbus.subscriptions;

-- 5. Invalid Data Detection
SELECT 
    'Invalid Email Format' AS issue_type,
    customer_id,
    contact_email AS invalid_value,
    company_name
FROM nimbus.customers
WHERE contact_email !~ '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
AND contact_email IS NOT NULL

UNION ALL

SELECT 
    'Invalid NPS Score' AS issue_type,
    customer_id,
    nps_score::TEXT AS invalid_value,
    company_name
FROM nimbus.customers
WHERE nps_score NOT BETWEEN 0 AND 10
AND nps_score IS NOT NULL

UNION ALL

SELECT 
    'Future Signup Date' AS issue_type,
    customer_id,
    signup_date::TEXT AS invalid_value,
    company_name
FROM nimbus.customers
WHERE signup_date > CURRENT_DATE;

-- 6. Duplicate Subscription Check
SELECT 
    customer_id,
    plan_id,
    status,
    COUNT(*) AS duplicate_count,
    ARRAY_AGG(subscription_id ORDER BY start_date) AS subscription_ids
FROM nimbus.subscriptions
WHERE status = 'active'
GROUP BY customer_id, plan_id, status
HAVING COUNT(*) > 1
ORDER BY duplicate_count DESC;

-- 7. Data Quality Summary Dashboard
WITH quality_metrics AS (
    SELECT 
        (SELECT COUNT(*) FROM nimbus.customers) AS total_customers,
        (SELECT COUNT(*) FROM nimbus.customers WHERE is_active) AS active_customers,
        (SELECT COUNT(DISTINCT contact_email) FROM nimbus.customers) AS unique_emails,
        (SELECT COUNT(*) FROM nimbus.customers WHERE nps_score IS NOT NULL) AS customers_with_nps,
        (SELECT COUNT(*) FROM nimbus.subscriptions) AS total_subscriptions,
        (SELECT COUNT(*) FROM nimbus.subscriptions WHERE status = 'active') AS active_subscriptions,
        (SELECT COUNT(*) FROM nimbus.support_tickets) AS total_tickets,
        (SELECT COUNT(*) FROM nimbus.daily_usage) AS usage_records
)
SELECT 
    total_customers,
    active_customers,
    ROUND(100.0 * active_customers / NULLIF(total_customers, 0), 1) AS active_pct,
    unique_emails,
    total_customers - unique_emails AS potential_duplicates,
    customers_with_nps,
    ROUND(100.0 * customers_with_nps / NULLIF(total_customers, 0), 1) AS nps_coverage_pct,
    total_subscriptions,
    active_subscriptions,
    total_tickets,
    usage_records
FROM quality_metrics;

-- 8. Inconsistent Churn Data
SELECT 
    customer_id,
    company_name,
    is_active,
    churned_at,
    churn_reason,
    CASE 
        WHEN is_active = TRUE AND churned_at IS NOT NULL THEN 'Active but has churn date'
        WHEN is_active = FALSE AND churned_at IS NULL THEN 'Inactive but no churn date'
        WHEN is_active = FALSE AND churn_reason IS NULL THEN 'Churned but no reason'
        ELSE 'OK'
    END AS data_issue
FROM nimbus.customers
WHERE (is_active = TRUE AND churned_at IS NOT NULL)
   OR (is_active = FALSE AND churned_at IS NULL)
   OR (is_active = FALSE AND churn_reason IS NULL)
ORDER BY churned_at DESC NULLS LAST;
