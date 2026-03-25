"""
NimbusAI Analytics Dashboard
Interactive Multi-Page Streamlit Dashboard
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# ─── PLOTLY TEMPLATE FOR LIGHT BACKGROUND ───
pio.templates["custom_light"] = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#333333', size=12),
        title=dict(font=dict(color='#333333', size=16)),
        xaxis=dict(
            title=dict(font=dict(color='#333333')),
            tickfont=dict(color='#333333'),
            gridcolor='rgba(0,0,0,0.1)'
        ),
        yaxis=dict(
            title=dict(font=dict(color='#333333')),
            tickfont=dict(color='#333333'),
            gridcolor='rgba(0,0,0,0.1)'
        ),
        legend=dict(font=dict(color='#333333'))
    )
)
pio.templates.default = "custom_light"

# ─── PAGE CONFIG ───
st.set_page_config(
    page_title="NimbusAI Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM CSS ───
st.markdown("""
<style>
    /* Force dark text colors for visibility */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #667eea !important;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        color: white !important;
        text-align: center;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: white !important;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
        color: white !important;
    }
    .metric-delta {
        font-size: 0.85rem;
        margin-top: 0.5rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #333 !important;
        border-bottom: 3px solid #667eea;
        padding-bottom: 0.5rem;
        margin: 2rem 0 1rem 0;
    }
    .insight-box {
        background: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        color: #333 !important;
    }
    .stMetric {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
        padding: 1rem;
        border-radius: 0.75rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    /* Fix all headers and text to be dark/visible */
    h1, h2, h3, h4, h5, h6 {
        color: #1e1e1e !important;
    }
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #667eea !important;
    }
    p, span, div {
        color: #333;
    }
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #f8f9fa;
    }
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {
        color: #333 !important;
    }
    /* Make sure metric labels are visible */
    [data-testid="stMetricLabel"] {
        color: #333 !important;
    }
    [data-testid="stMetricValue"] {
        color: #667eea !important;
    }
    [data-testid="stMetricDelta"] {
        color: #2ecc71 !important;
    }
    /* Chart titles */
    .js-plotly-plot .plotly .gtitle {
        fill: #333 !important;
    }
    
    /* ===== FORM ELEMENTS STYLING ===== */
    
    /* Selectbox / Dropdown */
    [data-testid="stSelectbox"] label,
    [data-testid="stSelectbox"] div[data-baseweb="select"] span,
    [data-testid="stSelectbox"] div[data-baseweb="select"] div {
        color: #333 !important;
    }
    [data-testid="stSelectbox"] > div > div {
        background-color: #ffffff !important;
        border: 1px solid #ddd !important;
    }
    [data-testid="stSelectbox"] svg {
        fill: #333 !important;
    }
    
    /* Dropdown menu options */
    [data-baseweb="popover"] li,
    [data-baseweb="popover"] div,
    [data-baseweb="menu"] li,
    [data-baseweb="menu"] div,
    ul[role="listbox"] li,
    div[role="listbox"] div {
        color: #333 !important;
        background-color: #fff !important;
    }
    ul[role="listbox"] li:hover,
    div[role="listbox"] div:hover,
    [data-baseweb="menu"] li:hover {
        background-color: #f0f0f0 !important;
    }
    
    /* Radio buttons */
    [data-testid="stRadio"] label,
    [data-testid="stRadio"] div,
    [data-testid="stRadio"] p,
    .stRadio label,
    .stRadio > div {
        color: #333 !important;
    }
    
    /* Multiselect */
    [data-testid="stMultiSelect"] label,
    [data-testid="stMultiSelect"] span,
    [data-testid="stMultiSelect"] div {
        color: #333 !important;
    }
    [data-testid="stMultiSelect"] > div > div {
        background-color: #ffffff !important;
        border: 1px solid #ddd !important;
    }
    
    /* Slider */
    [data-testid="stSlider"] label,
    [data-testid="stSlider"] div,
    .stSlider label,
    .stSlider > div > div > div {
        color: #333 !important;
    }
    
    /* Text input */
    [data-testid="stTextInput"] label,
    [data-testid="stTextInput"] input {
        color: #333 !important;
    }
    [data-testid="stTextInput"] input {
        background-color: #ffffff !important;
        border: 1px solid #ddd !important;
    }
    
    /* Number input */
    [data-testid="stNumberInput"] label,
    [data-testid="stNumberInput"] input {
        color: #333 !important;
    }
    
    /* Date input */
    [data-testid="stDateInput"] label,
    [data-testid="stDateInput"] input {
        color: #333 !important;
    }
    
    /* Checkbox */
    [data-testid="stCheckbox"] label,
    .stCheckbox label {
        color: #333 !important;
    }
    
    /* All labels globally */
    label, .stLabel {
        color: #333 !important;
    }
    
    /* Expander */
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] span,
    .streamlit-expanderHeader {
        color: #333 !important;
    }
    
    /* Tabs */
    [data-testid="stTabs"] button,
    .stTabs button {
        color: #333 !important;
    }
    
    /* Info, warning, error boxes */
    [data-testid="stAlert"] p,
    .stAlert p {
        color: #333 !important;
    }
    
    /* Table/Dataframe */
    [data-testid="stDataFrame"] th,
    [data-testid="stDataFrame"] td,
    .stDataFrame th,
    .stDataFrame td {
        color: #333 !important;
    }
    
    /* Download button */
    [data-testid="stDownloadButton"] button,
    .stDownloadButton button {
        color: #333 !important;
        background-color: #f0f2f6 !important;
        border: 1px solid #ddd !important;
    }
    
    /* Regular buttons */
    .stButton button {
        color: #fff !important;
        background-color: #667eea !important;
    }
    
    /* Sidebar specific overrides */
    section[data-testid="stSidebar"] * {
        color: #333 !important;
    }
    section[data-testid="stSidebar"] .stButton button {
        color: #fff !important;
    }
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
        color: #667eea !important;
    }
    
    /* Main content area */
    .main .block-container {
        color: #333 !important;
    }
    
    /* Fix any white text on white background */
    .element-container, .stMarkdown, .row-widget {
        color: #333 !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── DATA GENERATION ───
@st.cache_data
def load_data():
    """Generate sample data for dashboard."""
    np.random.seed(42)
    
    # Date ranges
    dates = pd.date_range(start='2023-01-01', end='2025-03-01', freq='M')
    
    # MRR Data
    mrr_data = pd.DataFrame({
        'date': dates,
        'mrr': np.cumsum(np.random.randint(8000, 20000, len(dates))) + 100000,
        'customers': np.cumsum(np.random.randint(15, 40, len(dates))) + 200,
        'new_customers': np.random.randint(20, 60, len(dates)),
        'churned_customers': np.random.randint(5, 20, len(dates))
    })
    mrr_data['growth_rate'] = mrr_data['mrr'].pct_change() * 100
    
    # Plan Distribution
    plans = pd.DataFrame({
        'plan': ['Free', 'Starter', 'Professional', 'Enterprise'],
        'customers': [450, 520, 380, 150],
        'mrr': [0, 6240, 14820, 14850],
        'churn_rate': [8.5, 4.2, 2.8, 1.5]
    })
    
    # Customer Data
    n_customers = 500
    customers = pd.DataFrame({
        'customer_id': range(1, n_customers + 1),
        'company': [f"Company {i}" for i in range(1, n_customers + 1)],
        'industry': np.random.choice(['Technology', 'Healthcare', 'Finance', 'Retail', 'Education', 'Manufacturing'], n_customers),
        'plan': np.random.choice(['Free', 'Starter', 'Professional', 'Enterprise'], n_customers, p=[0.3, 0.35, 0.25, 0.1]),
        'mrr': np.random.choice([0, 12, 39, 99], n_customers, p=[0.3, 0.35, 0.25, 0.1]),
        'health_score': np.clip(np.random.normal(70, 20, n_customers), 0, 100).round(0),
        'nps_score': np.clip(np.random.normal(7.5, 2, n_customers), 0, 10).round(0),
        'days_since_login': np.random.exponential(scale=10, size=n_customers).astype(int),
        'support_tickets': np.random.poisson(lam=2, size=n_customers),
        'signup_date': pd.date_range(start='2023-01-01', periods=n_customers, freq='D')
    })
    
    # Daily Usage
    usage_dates = pd.date_range(start='2024-01-01', end='2025-03-01', freq='D')
    usage = pd.DataFrame({
        'date': usage_dates,
        'dau': np.random.randint(800, 1200, len(usage_dates)),
        'sessions': np.random.randint(2000, 4000, len(usage_dates)),
        'api_calls': np.random.randint(50000, 100000, len(usage_dates)),
        'page_views': np.random.randint(10000, 25000, len(usage_dates))
    })
    
    # Support Tickets
    tickets = pd.DataFrame({
        'date': pd.date_range(start='2024-01-01', periods=400, freq='D'),
        'tickets_opened': np.random.poisson(lam=15, size=400),
        'tickets_resolved': np.random.poisson(lam=14, size=400),
        'avg_response_hours': np.random.exponential(scale=4, size=400),
        'satisfaction': np.clip(np.random.normal(4.2, 0.5, 400), 1, 5)
    })
    
    return {
        'mrr': mrr_data,
        'plans': plans,
        'customers': customers,
        'usage': usage,
        'tickets': tickets
    }

data = load_data()

# ─── SIDEBAR ───
st.sidebar.markdown("## 📊 NimbusAI Analytics")
st.sidebar.markdown("---")

# Navigation
pages = {
    "🏠 Overview": "overview",
    "💰 Revenue": "revenue",
    "👥 Customers": "customers",
    "📈 Engagement": "engagement",
    "🎫 Support": "support",
    "📋 Data Explorer": "explorer"
}

selected_page = st.sidebar.radio("Navigation", list(pages.keys()), label_visibility="collapsed")
page = pages[selected_page]

# Date filter
st.sidebar.markdown("---")
st.sidebar.markdown("### 📅 Date Range")
date_range = st.sidebar.selectbox(
    "Select period",
    ["Last 7 days", "Last 30 days", "Last 90 days", "Last 12 months", "All time"],
    index=3
)

# ─── HELPER FUNCTIONS ───
def create_metric_card(label, value, delta=None, delta_color="normal"):
    """Create a styled metric card."""
    delta_html = ""
    if delta:
        color = "#2ecc71" if delta_color == "normal" and delta.startswith("+") else "#e74c3c" if delta.startswith("-") else "#f39c12"
        delta_html = f'<div class="metric-delta" style="color: {color};">{delta}</div>'
    
    return f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """

def format_currency(value):
    """Format number as currency."""
    if value >= 1000000:
        return f"${value/1000000:.2f}M"
    elif value >= 1000:
        return f"${value/1000:.1f}K"
    return f"${value:.0f}"

def format_number(value):
    """Format large numbers."""
    if value >= 1000000:
        return f"{value/1000000:.2f}M"
    elif value >= 1000:
        return f"{value/1000:.1f}K"
    return f"{value:.0f}"

# ─── PAGE: OVERVIEW ───
if page == "overview":
    st.markdown('<h1 class="main-header">📊 NimbusAI Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    # Key Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    
    current_mrr = data['mrr']['mrr'].iloc[-1]
    prev_mrr = data['mrr']['mrr'].iloc[-2]
    mrr_growth = ((current_mrr - prev_mrr) / prev_mrr * 100)
    
    with col1:
        st.metric("💰 MRR", format_currency(current_mrr), f"+{mrr_growth:.1f}%")
    
    with col2:
        total_customers = data['mrr']['customers'].iloc[-1]
        new_this_month = data['mrr']['new_customers'].iloc[-1]
        st.metric("👥 Total Customers", format_number(total_customers), f"+{new_this_month} new")
    
    with col3:
        avg_health = data['customers']['health_score'].mean()
        st.metric("❤️ Avg Health Score", f"{avg_health:.0f}/100", "Healthy")
    
    with col4:
        avg_nps = data['customers']['nps_score'].mean()
        st.metric("😊 NPS Score", f"{avg_nps:.1f}", "+0.3 vs last month")
    
    st.markdown("---")
    
    # Charts Row 1
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📈 MRR Growth Trend")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=data['mrr']['date'],
            y=data['mrr']['mrr'],
            mode='lines+markers',
            name='MRR',
            line=dict(color='#667eea', width=3),
            fill='tozeroy',
            fillcolor='rgba(102, 126, 234, 0.2)'
        ))
        fig.update_layout(
            height=350,
            margin=dict(l=20, r=20, t=20, b=20),
            xaxis_title="",
            yaxis_title="MRR ($)",
            hovermode='x unified',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#333')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 📊 Plan Distribution")
        fig = px.pie(
            data['plans'], 
            values='customers', 
            names='plan',
            color='plan',
            color_discrete_map={
                'Free': '#95a5a6',
                'Starter': '#3498db',
                'Professional': '#9b59b6',
                'Enterprise': '#f39c12'
            },
            hole=0.4
        )
        fig.update_layout(height=350, margin=dict(l=20, r=20, t=20, b=20), font=dict(color='#333'))
        st.plotly_chart(fig, use_container_width=True)
    
    # Charts Row 2
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 👥 Customer Growth")
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=data['mrr']['date'],
            y=data['mrr']['new_customers'],
            name='New Customers',
            marker_color='#2ecc71'
        ))
        fig.add_trace(go.Bar(
            x=data['mrr']['date'],
            y=-data['mrr']['churned_customers'],
            name='Churned',
            marker_color='#e74c3c'
        ))
        fig.update_layout(
            height=300,
            barmode='relative',
            margin=dict(l=20, r=20, t=20, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 🏢 MRR by Industry")
        industry_mrr = data['customers'].groupby('industry')['mrr'].sum().sort_values(ascending=True)
        fig = px.bar(
            x=industry_mrr.values,
            y=industry_mrr.index,
            orientation='h',
            color=industry_mrr.values,
            color_continuous_scale='Blues'
        )
        fig.update_layout(
            height=300,
            margin=dict(l=20, r=20, t=20, b=20),
            showlegend=False,
            coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True)

# ─── PAGE: REVENUE ───
elif page == "revenue":
    st.markdown('<h1 class="main-header">💰 Revenue Analytics</h1>', unsafe_allow_html=True)
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total MRR", format_currency(data['mrr']['mrr'].iloc[-1]), "+12.5%")
    with col2:
        arr = data['mrr']['mrr'].iloc[-1] * 12
        st.metric("ARR", format_currency(arr), "+15.2%")
    with col3:
        arpu = data['mrr']['mrr'].iloc[-1] / data['mrr']['customers'].iloc[-1]
        st.metric("ARPU", format_currency(arpu), "+$2.50")
    with col4:
        ltv = arpu * 24  # Assuming 24 month average lifetime
        st.metric("Est. LTV", format_currency(ltv), "+8.3%")
    
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📈 Revenue Trend")
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(
            go.Scatter(x=data['mrr']['date'], y=data['mrr']['mrr'], 
                      name="MRR", fill='tozeroy', line=dict(color='#667eea')),
            secondary_y=False
        )
        fig.add_trace(
            go.Scatter(x=data['mrr']['date'], y=data['mrr']['growth_rate'], 
                      name="Growth %", line=dict(color='#2ecc71', dash='dash')),
            secondary_y=True
        )
        fig.update_layout(height=400, hovermode='x unified')
        fig.update_yaxes(title_text="MRR ($)", secondary_y=False)
        fig.update_yaxes(title_text="Growth %", secondary_y=True)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 💎 MRR by Plan")
        fig = px.bar(
            data['plans'],
            x='plan',
            y='mrr',
            color='plan',
            color_discrete_map={
                'Free': '#95a5a6',
                'Starter': '#3498db',
                'Professional': '#9b59b6',
                'Enterprise': '#f39c12'
            }
        )
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Revenue breakdown table
    st.markdown("### 📊 Plan Performance")
    plan_df = data['plans'].copy()
    plan_df['customers'] = plan_df['customers'].apply(lambda x: f"{x:,}")
    plan_df['mrr'] = plan_df['mrr'].apply(lambda x: f"${x:,}")
    plan_df['churn_rate'] = plan_df['churn_rate'].apply(lambda x: f"{x}%")
    st.dataframe(plan_df, use_container_width=True, hide_index=True)

# ─── PAGE: CUSTOMERS ───
elif page == "customers":
    st.markdown('<h1 class="main-header">👥 Customer Insights</h1>', unsafe_allow_html=True)
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    total_customers = len(data['customers'])
    healthy = len(data['customers'][data['customers']['health_score'] >= 70])
    at_risk = len(data['customers'][(data['customers']['health_score'] >= 40) & (data['customers']['health_score'] < 70)])
    critical = len(data['customers'][data['customers']['health_score'] < 40])
    
    with col1:
        st.metric("Total Customers", f"{total_customers:,}", "+45 this month")
    with col2:
        st.metric("Healthy", f"{healthy:,}", f"{healthy/total_customers*100:.0f}%", delta_color="normal")
    with col3:
        st.metric("At Risk", f"{at_risk:,}", f"{at_risk/total_customers*100:.0f}%", delta_color="off")
    with col4:
        st.metric("Critical", f"{critical:,}", f"{critical/total_customers*100:.0f}%", delta_color="inverse")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🏥 Health Score Distribution")
        fig = px.histogram(
            data['customers'],
            x='health_score',
            nbins=20,
            color_discrete_sequence=['#667eea']
        )
        fig.add_vline(x=70, line_dash="dash", line_color="green", annotation_text="Healthy")
        fig.add_vline(x=40, line_dash="dash", line_color="red", annotation_text="At Risk")
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 😊 NPS Distribution")
        nps_counts = data['customers']['nps_score'].value_counts().sort_index()
        colors = ['#e74c3c' if x <= 6 else '#f39c12' if x <= 8 else '#2ecc71' for x in nps_counts.index]
        fig = px.bar(x=nps_counts.index, y=nps_counts.values, color=nps_counts.index,
                    color_discrete_sequence=colors)
        fig.update_layout(height=350, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Customer table
    st.markdown("### 📋 Customer List")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        plan_filter = st.multiselect("Plan", data['customers']['plan'].unique())
    with col2:
        industry_filter = st.multiselect("Industry", data['customers']['industry'].unique())
    with col3:
        health_filter = st.slider("Health Score", 0, 100, (0, 100))
    
    filtered_df = data['customers'].copy()
    if plan_filter:
        filtered_df = filtered_df[filtered_df['plan'].isin(plan_filter)]
    if industry_filter:
        filtered_df = filtered_df[filtered_df['industry'].isin(industry_filter)]
    filtered_df = filtered_df[(filtered_df['health_score'] >= health_filter[0]) & 
                               (filtered_df['health_score'] <= health_filter[1])]
    
    st.dataframe(
        filtered_df[['company', 'industry', 'plan', 'mrr', 'health_score', 'nps_score', 'days_since_login']].head(20),
        use_container_width=True,
        hide_index=True
    )

# ─── PAGE: ENGAGEMENT ───
elif page == "engagement":
    st.markdown('<h1 class="main-header">📈 Engagement Metrics</h1>', unsafe_allow_html=True)
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_dau = data['usage']['dau'].mean()
        st.metric("Avg DAU", format_number(avg_dau), "+5.2%")
    with col2:
        avg_sessions = data['usage']['sessions'].mean()
        st.metric("Avg Daily Sessions", format_number(avg_sessions), "+8.1%")
    with col3:
        total_api = data['usage']['api_calls'].sum()
        st.metric("Total API Calls", format_number(total_api), "+12.3%")
    with col4:
        avg_pages = data['usage']['page_views'].mean()
        st.metric("Avg Page Views/Day", format_number(avg_pages), "+3.7%")
    
    st.markdown("---")
    
    # DAU Trend
    st.markdown("### 📊 Daily Active Users")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=data['usage']['date'],
        y=data['usage']['dau'],
        mode='lines',
        name='DAU',
        line=dict(color='#667eea', width=2),
        fill='tozeroy',
        fillcolor='rgba(102, 126, 234, 0.2)'
    ))
    # Add 7-day moving average
    ma7 = data['usage']['dau'].rolling(7).mean()
    fig.add_trace(go.Scatter(
        x=data['usage']['date'],
        y=ma7,
        mode='lines',
        name='7-day MA',
        line=dict(color='#e74c3c', width=2, dash='dash')
    ))
    fig.update_layout(height=400, hovermode='x unified')
    st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔄 Sessions vs API Calls")
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(
            go.Bar(x=data['usage']['date'], y=data['usage']['sessions'], 
                  name="Sessions", marker_color='#3498db'),
            secondary_y=False
        )
        fig.add_trace(
            go.Scatter(x=data['usage']['date'], y=data['usage']['api_calls'], 
                      name="API Calls", line=dict(color='#e74c3c')),
            secondary_y=True
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 📱 Usage by Day of Week")
        data['usage']['day_of_week'] = pd.to_datetime(data['usage']['date']).dt.day_name()
        dow_usage = data['usage'].groupby('day_of_week')['dau'].mean().reindex([
            'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
        ])
        fig = px.bar(x=dow_usage.index, y=dow_usage.values, color=dow_usage.values,
                    color_continuous_scale='Blues')
        fig.update_layout(height=350, showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

# ─── PAGE: SUPPORT ───
elif page == "support":
    st.markdown('<h1 class="main-header">🎫 Support Analytics</h1>', unsafe_allow_html=True)
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_tickets = data['tickets']['tickets_opened'].sum()
        st.metric("Total Tickets", format_number(total_tickets), "-5.2%")
    with col2:
        resolution_rate = data['tickets']['tickets_resolved'].sum() / data['tickets']['tickets_opened'].sum() * 100
        st.metric("Resolution Rate", f"{resolution_rate:.1f}%", "+2.1%")
    with col3:
        avg_response = data['tickets']['avg_response_hours'].mean()
        st.metric("Avg Response Time", f"{avg_response:.1f}h", "-0.5h")
    with col4:
        avg_csat = data['tickets']['satisfaction'].mean()
        st.metric("CSAT Score", f"{avg_csat:.2f}/5", "+0.1")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Ticket Volume")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=data['tickets']['date'],
            y=data['tickets']['tickets_opened'],
            name='Opened',
            line=dict(color='#e74c3c')
        ))
        fig.add_trace(go.Scatter(
            x=data['tickets']['date'],
            y=data['tickets']['tickets_resolved'],
            name='Resolved',
            line=dict(color='#2ecc71')
        ))
        fig.update_layout(height=350, hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### ⏱️ Response Time Trend")
        fig = go.Figure()
        ma7 = data['tickets']['avg_response_hours'].rolling(7).mean()
        fig.add_trace(go.Scatter(
            x=data['tickets']['date'],
            y=ma7,
            mode='lines',
            fill='tozeroy',
            line=dict(color='#f39c12')
        ))
        fig.add_hline(y=4, line_dash="dash", line_color="green", annotation_text="Target: 4h")
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    # CSAT Distribution
    st.markdown("### 😊 Customer Satisfaction Distribution")
    csat_dist = pd.cut(data['tickets']['satisfaction'], bins=[0, 2, 3, 4, 5], labels=['Poor', 'Fair', 'Good', 'Excellent']).value_counts()
    fig = px.pie(values=csat_dist.values, names=csat_dist.index, hole=0.4,
                color_discrete_sequence=['#e74c3c', '#f39c12', '#3498db', '#2ecc71'])
    fig.update_layout(height=350)
    st.plotly_chart(fig, use_container_width=True)

# ─── PAGE: DATA EXPLORER ───
elif page == "explorer":
    st.markdown('<h1 class="main-header">📋 Data Explorer</h1>', unsafe_allow_html=True)
    
    # Dataset selector
    dataset = st.selectbox("Select Dataset", ["Customers", "MRR History", "Usage Data", "Support Tickets"])
    
    if dataset == "Customers":
        df = data['customers']
    elif dataset == "MRR History":
        df = data['mrr']
    elif dataset == "Usage Data":
        df = data['usage']
    else:
        df = data['tickets']
    
    st.markdown("### 📊 Dataset Overview")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Rows", f"{len(df):,}")
    with col2:
        st.metric("Columns", f"{len(df.columns)}")
    with col3:
        st.metric("Memory", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")
    
    st.markdown("### 📈 Data Preview")
    st.dataframe(df, use_container_width=True, height=400)
    
    st.markdown("### 📉 Column Statistics")
    st.dataframe(df.describe(), use_container_width=True)
    
    # Download button
    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name=f"{dataset.lower().replace(' ', '_')}.csv",
        mime="text/csv"
    )

# ─── FOOTER ───
st.sidebar.markdown("---")
st.sidebar.markdown("### ℹ️ About")
st.sidebar.info("""
**NimbusAI Analytics Dashboard**

Built with Streamlit & Plotly

📊 Real-time SaaS metrics
👥 Customer health tracking
📈 Engagement analytics
🎫 Support monitoring
""")
