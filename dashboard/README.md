# NimbusAI Analytics Dashboard

## 📊 Interactive Multi-Page Dashboard

A comprehensive Streamlit dashboard for analyzing SaaS metrics.

## Features

- **🏠 Overview**: Executive summary with key metrics
- **💰 Revenue**: MRR trends, plan breakdown, forecasting
- **👥 Customers**: Health scores, NPS, customer segmentation
- **📈 Engagement**: DAU, sessions, API usage patterns
- **🎫 Support**: Ticket volume, response times, CSAT
- **📋 Data Explorer**: Interactive data tables with filters

## Quick Start

### 1. Install Dependencies

```bash
cd dashboard
pip install -r requirements.txt
```

### 2. Run the Dashboard

```bash
streamlit run dashboard_app.py
```

### 3. Open in Browser

The dashboard will automatically open at `http://localhost:8501`

## Screenshots

### Overview Page
- Real-time MRR and customer metrics
- Growth trend visualization
- Plan distribution pie chart

### Revenue Analytics
- Monthly/Quarterly MRR trends
- ARR projections
- Revenue by plan breakdown

### Customer Insights
- Health score distribution
- NPS analysis
- At-risk customer identification

### Engagement Metrics
- Daily Active Users (DAU)
- Session analytics
- API usage patterns

### Support Analytics
- Ticket volume trends
- Response time tracking
- CSAT score monitoring

## Technical Stack

- **Frontend**: Streamlit
- **Visualization**: Plotly
- **Data Processing**: Pandas, NumPy
- **Styling**: Custom CSS

## Customization

### Connecting to Real Data

Replace the `load_data()` function in `dashboard_app.py` to connect to your actual database:

```python
@st.cache_data
def load_data():
    # Connect to PostgreSQL
    import psycopg2
    conn = psycopg2.connect("your_connection_string")
    
    # Load data
    mrr_data = pd.read_sql("SELECT * FROM mrr_metrics", conn)
    customers = pd.read_sql("SELECT * FROM customers", conn)
    # ...
    
    return {'mrr': mrr_data, 'customers': customers, ...}
```

### Adding New Pages

1. Add page to the `pages` dictionary in sidebar
2. Create new `elif page == "your_page":` section
3. Add your visualizations

## Requirements

- Python 3.8+
- Streamlit 1.28+
- Plotly 5.18+
- Pandas 2.0+
