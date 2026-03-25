# 📊 NimbusAI Analytics - Data Analysis Portfolio

> **Focus Area:** Customer Churn & Retention Analysis

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://nimbusai-analytics-x6f9hvnovhpbj4aho2ro86.streamlit.app/)

## 🎯 Project Overview

This project analyzes customer behavior, churn patterns, and retention metrics for NimbusAI, a B2B SaaS platform. The analysis covers 1,500+ customers, 10,000+ users, and 100,000+ event logs.

### Key Findings
1. **Revenue Concentration Risk** - Enterprise customers (10%) generate 45% of MRR
2. **12% Customers at Critical Risk** - $45K MRR at risk requiring intervention
3. **Engagement Predicts Churn** - Users inactive >14 days have 3x higher churn probability

---

## 📁 Project Structure

```
NimbusAI-Analytics/
│
├── 📂 sql_queries/                    # PostgreSQL Queries
│   ├── 01_joins_aggregation.sql       # Revenue & Customer Distribution
│   ├── 02_window_functions.sql        # Rankings (ROW_NUMBER, RANK, LAG, NTILE)
│   ├── 03_cte_subqueries.sql          # Health Score & Churn Risk ⭐
│   ├── 04_time_series.sql             # Growth Metrics & MoM Analysis
│   └── 05_duplicate_detection.sql     # Data Quality Checks
│
├── 📂 mongodb_queries/                # MongoDB Queries
│   ├── 01_aggregation_pipelines.js    # $group, $lookup, $facet, $unwind
│   ├── 02_crud_operations.js          # Insert, Find, Update, Delete, Bulk
│   └── 03_data_analysis.js            # Cohort, Pareto, Segmentation
│
├── 📂 python/                         # Python Analysis Scripts
│   ├── 01_data_processing.py          # ETL Pipeline & Data Cleaning
│   ├── 02_analysis.py                 # Statistical Analysis & Churn Factors
│   └── 03_visualizations.py           # Matplotlib Charts & Graphs
│
├── 📂 dashboard/                      # Streamlit Dashboard
│   ├── dashboard_app.py               # Main Dashboard Application
│   ├── requirements.txt               # Python Dependencies
│   └── README.md                      # Dashboard Setup Guide
│
├── 📂 presentation/                   # Presentation Files
│   ├── presentation.html              # Interactive Reveal.js Slides
│   └── presentation_outline.md        # Markdown Outline
│
├── 📄 nimbus_core.sql                 # PostgreSQL Database Schema + Data
├── 📄 nimbus_events.js                # MongoDB Events Collection
└── 📄 requirements.txt                # Root Dependencies
```

---

## 🛠️ Technical Stack

| Category | Technologies |
|----------|-------------|
| **SQL** | PostgreSQL (JOINs, CTEs, Window Functions, Time Series) |
| **NoSQL** | MongoDB (Aggregation Pipelines, CRUD, Analytics) |
| **Python** | pandas, numpy, scipy, matplotlib |
| **Dashboard** | Streamlit, Plotly |
| **Presentation** | Reveal.js |

---

## 📊 SQL Queries Highlights

### 1. JOINs & Aggregation
- Revenue by Plan Tier
- Geographic Distribution
- Signup Source Analysis

### 2. Window Functions
- Customer Rankings (ROW_NUMBER, RANK)
- Month-over-Month Growth (LAG)
- Customer Segmentation (NTILE)

### 3. CTEs & Subqueries ⭐
- **Customer Health Score** - Multi-factor scoring (0-100)
- **Churn Risk Prediction** - At-risk customer identification
- **Revenue at Risk** - Dollar impact analysis

### 4. Time Series
- MRR Trend Analysis
- Weekly Signup Patterns
- Churn Rate Over Time

### 5. Data Quality
- Duplicate Detection
- Data Completeness Report
- Invalid Data Identification

---

## 🍃 MongoDB Queries Highlights

### Aggregation Pipelines
- Event Type Distribution
- Monthly Activity Trends
- NPS Survey Analysis (Promoters/Detractors)
- Feature Usage Patterns

### Advanced Analytics
- Cohort Retention Analysis
- Pareto Analysis (80/20 Rule)
- Customer Segmentation by Behavior

---

## 🐍 Python Analysis Highlights

### Statistical Tests
- **Chi-Square Test** - Plan Tier vs Churn correlation
- **T-Test** - NPS Score comparison (Churned vs Retained)
- **Correlation Analysis** - Churn factor identification

### Key Correlations with Churn
| Factor | Correlation |
|--------|-------------|
| Days Since Login | +0.45 (Strong) |
| NPS Score | -0.38 (Moderate) |
| Feature Adoption | -0.32 (Moderate) |

### Health Score Model
```
Health Score = Engagement (25%) + Activity (20%) + 
               Adoption (20%) + NPS (20%) + Support (15%)
```

---

## 📈 Dashboard Pages

| Page | Description |
|------|-------------|
| 🏠 **Overview** | Executive summary, MRR trends, key metrics |
| 💰 **Revenue** | Plan breakdown, ARR, growth analysis |
| 👥 **Customers** | Health scores, NPS, segmentation |
| 📈 **Engagement** | DAU, sessions, usage patterns |
| 🎫 **Support** | Ticket volume, response times, CSAT |
| 📋 **Data Explorer** | Interactive data tables with filters |

### 🔗 Live Dashboard
**[https://nimbusai-analytics-x6f9hvnovhpbj4aho2ro86.streamlit.app/](https://nimbusai-analytics-x6f9hvnovhpbj4aho2ro86.streamlit.app/)**

---

## 🚀 Quick Start

### Run Dashboard Locally
```bash
# Clone repository
git clone https://github.com/rohanvaid1/NimbusAI-Analytics.git
cd NimbusAI-Analytics

# Install dependencies
pip install -r requirements.txt

# Run dashboard
streamlit run dashboard/dashboard_app.py
```

### Open Presentation
```bash
# Open in browser
start presentation/presentation.html
```

---

## 💡 Recommendations

Based on analysis:

1. **Implement Health Score Alerts** - Proactive outreach when score < 50
2. **Re-engagement Campaign** - Target users inactive 7+ days
3. **Enterprise Focus** - Lowest churn (1.5%), highest LTV

---

## 📬 Contact

**Author:** Rohan Vaid  
**GitHub:** [@rohanvaid1](https://github.com/rohanvaid1)

---

## 📄 License

This project is for educational/portfolio purposes.
