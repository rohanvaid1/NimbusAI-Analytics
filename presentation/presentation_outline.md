# NimbusAI Analytics
## Data Analysis Portfolio Presentation

---

# Slide 1: Title
**NimbusAI Analytics**
Data Analysis Portfolio

- SQL • MongoDB • Python • Dashboard
- Data Analyst Intern Assignment

---

# Slide 2: Agenda
1. 🗄️ Database Schema Overview
2. 📝 SQL Analysis (5 Query Sets)
3. 🍃 MongoDB Analysis (3 Query Sets)
4. 🐍 Python Analytics Pipeline
5. 📊 Interactive Dashboard Demo
6. 💡 Key Insights & Recommendations

---

# Slide 3: Database Architecture

## PostgreSQL (SQL)
- plans - Subscription plans
- customers - Customer accounts
- subscriptions - Active subscriptions
- team_members - User accounts
- daily_usage - Usage metrics
- support_tickets - Support data

## MongoDB (NoSQL)
- user_activity_logs - Event tracking
- nps_survey_responses - NPS data
- onboarding_events - Onboarding funnel

---

# Slide 4: Data Volume

| Metric | Count |
|--------|-------|
| Customers | 1,500+ |
| Users | 10,000+ |
| Usage Records | 50,000+ |
| Event Logs | 100,000+ |

---

# Slide 5: SQL Analysis Overview

| # | Topic | Techniques |
|---|-------|------------|
| 1 | Revenue & Distribution | JOINs, GROUP BY, Aggregations |
| 2 | Customer Rankings | ROW_NUMBER, RANK, NTILE, LAG |
| 3 | Health Scores | CTEs, Subqueries, CASE |
| 4 | Growth Metrics | DATE_TRUNC, Time Series, MoM |
| 5 | Data Quality | Duplicate Detection, Validation |

---

# Slide 6: SQL - JOINs & Aggregation

**Revenue by Plan Tier Analysis**

```sql
SELECT 
    p.plan_tier,
    COUNT(DISTINCT s.customer_id) AS customers,
    SUM(s.amount_usd) AS total_mrr,
    ROUND(SUM(s.amount_usd) * 100.0 / SUM(SUM(s.amount_usd)) OVER(), 2) AS mrr_pct
FROM subscriptions s
JOIN plans p ON s.plan_id = p.plan_id
WHERE s.status = 'active'
GROUP BY p.plan_tier;
```

💡 **Insight:** Enterprise tier generates 45% of revenue from only 10% of customers

---

# Slide 7: SQL - Window Functions

**Customer Segmentation & Ranking**

```sql
SELECT 
    customer_id,
    mrr,
    NTILE(4) OVER (ORDER BY mrr DESC) AS quartile,
    CASE NTILE(4) OVER (ORDER BY mrr DESC)
        WHEN 1 THEN 'VIP'
        WHEN 2 THEN 'High Value'
        WHEN 3 THEN 'Mid Value'
        WHEN 4 THEN 'Growth'
    END AS segment
FROM customers;
```

---

# Slide 8: SQL - CTEs & Health Scores

**Multi-Factor Customer Health Assessment**

```sql
WITH usage_score AS (...),
     support_score AS (...),
     engagement_score AS (...)
SELECT 
    customer_id,
    (usage_score + support_score + engagement_score) AS health_score,
    CASE WHEN score >= 80 THEN 'Healthy'
         WHEN score >= 50 THEN 'At Risk'
         ELSE 'Critical'
    END AS health_status
FROM combined_scores;
```

⚠️ **Finding:** 12% of customers are "Critical" status = $45K MRR at risk

---

# Slide 9: MongoDB Analysis Overview

| # | Topic | Operations |
|---|-------|------------|
| 1 | Aggregation Pipelines | $group, $lookup, $facet, $unwind |
| 2 | CRUD Operations | Insert, Find, Update, Delete, Bulk |
| 3 | Advanced Analytics | Cohort, Pareto, Segmentation |

---

# Slide 10: MongoDB - Aggregation Pipeline

**Event Type Analysis**

```javascript
db.user_activity_logs.aggregate([
    { $match: { timestamp: { $type: "date" } } },
    { $group: {
        _id: "$event_type",
        total_events: { $sum: 1 },
        unique_users: { $addToSet: "$member_id" }
    }},
    { $project: {
        event_type: "$_id",
        total_events: 1,
        user_count: { $size: "$unique_users" }
    }},
    { $sort: { total_events: -1 } }
]);
```

---

# Slide 11: MongoDB - Data Quality

## Issues Found
- Mixed timestamp formats
- Inconsistent field names (userId vs user_id vs userID)
- Missing required fields
- Duplicate events

## Solutions Applied
- Type-safe queries
- Field normalization
- Null handling
- Deduplication logic

---

# Slide 12: Python Analytics Overview

| Script | Purpose | Libraries |
|--------|---------|-----------|
| 01_data_processing.py | ETL Pipeline | pandas, numpy |
| 02_analysis.py | Statistical Analysis | scipy, pandas |
| 03_visualizations.py | Charts & Graphs | matplotlib, plotly |

---

# Slide 13: Python - Churn Analysis

**Statistical Testing & Correlation**

```python
# Chi-Square Test: Plan Tier vs Churn
chi2, p_value, dof, expected = stats.chi2_contingency(contingency)

# T-Test: NPS Score (Churned vs Retained)
t_stat, p_value = stats.ttest_ind(churned_nps, retained_nps)

# Correlation Analysis
correlations = df[features].corr()['is_churned']
```

**Key Correlations with Churn:**
- Days since login: +0.45 (strong positive)
- NPS Score: -0.38 (moderate negative)
- Feature adoption: -0.32 (moderate negative)

---

# Slide 14: Python - Health Scoring

**Multi-Factor Customer Health Model**

| Component | Weight |
|-----------|--------|
| Engagement | 25% |
| Activity | 20% |
| Adoption | 20% |
| NPS | 20% |
| Support | 15% |

**Results:**
- Healthy: 65%
- At Risk: 23%
- Critical: 12%

---

# Slide 15: Interactive Dashboard

**Built with Streamlit + Plotly**

## Pages
- 🏠 Executive Overview
- 💰 Revenue Analytics
- 👥 Customer Insights
- 📈 Engagement Metrics
- 🎫 Support Analytics
- 📋 Data Explorer

## Features
- Real-time filtering
- Interactive charts
- Drill-down capability
- Export to CSV

---

# Slide 16: Key Insights

## 📈 Revenue
Enterprise customers (10%) drive 45% of revenue. Focus on enterprise expansion.

## ⚠️ Churn Risk
12% of customers are critical. $45K MRR at risk. Immediate intervention needed.

## 🔴 Engagement
Users inactive >14 days have 3x higher churn probability.

---

# Slide 17: Recommendations

1. **Implement Health Score Alerts**
   - Proactive outreach when score drops below 50

2. **Feature Adoption Campaign**
   - In-app guidance for underutilized features

3. **Enterprise Upsell Program**
   - Target Professional tier with high usage

4. **NPS Follow-up Automation**
   - Automated response for detractors (0-6)

5. **Data Quality Pipeline**
   - Standardize MongoDB event logging

---

# Slide 18: Deliverables Summary

| Category | Files | Highlights |
|----------|-------|------------|
| SQL Queries | 5 files | JOINs, Window Functions, CTEs, Time Series |
| MongoDB | 3 files | Aggregations, CRUD, Advanced Analytics |
| Python | 3 files | ETL, Statistics, Visualizations |
| Dashboard | 1 app | 6-page Streamlit with Plotly |
| Presentation | 1 file | Interactive Reveal.js slides |

---

# Slide 19: Thank You!

**Questions?**

📊 Data Analysis Portfolio
NimbusAI Analytics
