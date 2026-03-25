"""
Python Script 3: Data Visualizations
NimbusAI Analytics - Charts & Graphs using Matplotlib
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12

# Color palette
COLORS = {
    'primary': '#3498db',
    'success': '#2ecc71',
    'warning': '#f39c12',
    'danger': '#e74c3c',
    'info': '#9b59b6',
    'dark': '#34495e',
    'light': '#ecf0f1'
}

PLAN_COLORS = {
    'free': '#95a5a6',
    'starter': '#3498db',
    'professional': '#9b59b6',
    'enterprise': '#f39c12'
}


def generate_visualization_data() -> Dict[str, pd.DataFrame]:
    """Generate sample data for visualizations."""
    np.random.seed(42)
    
    # Monthly MRR data
    dates = pd.date_range(start='2023-01-01', periods=24, freq='M')
    mrr_data = pd.DataFrame({
        'month': dates,
        'mrr': np.cumsum(np.random.randint(5000, 15000, 24)) + 50000,
        'customers': np.cumsum(np.random.randint(10, 30, 24)) + 100
    })
    
    # Plan distribution
    plan_data = pd.DataFrame({
        'plan': ['Free', 'Starter', 'Professional', 'Enterprise'],
        'customers': [250, 350, 300, 100],
        'mrr': [0, 4200, 11700, 9900]
    })
    
    # Churn data
    churn_data = pd.DataFrame({
        'month': dates,
        'churn_rate': np.clip(np.random.normal(loc=5, scale=1.5, size=24), 2, 10)
    })
    
    # Cohort retention
    cohort_data = pd.DataFrame({
        'cohort': ['2023-Q1', '2023-Q2', '2023-Q3', '2023-Q4', '2024-Q1', '2024-Q2'],
        'month_0': [100, 100, 100, 100, 100, 100],
        'month_1': [85, 88, 82, 90, 87, 91],
        'month_2': [72, 75, 70, 78, 74, 80],
        'month_3': [65, 68, 63, 72, 68, 74],
        'month_6': [55, 58, 52, 62, 58, 65],
        'month_12': [42, 45, 40, 50, 45, 52]
    })
    
    # NPS distribution
    nps_data = pd.DataFrame({
        'score': range(0, 11),
        'count': [15, 20, 25, 30, 40, 60, 80, 120, 150, 180, 200]
    })
    
    # Industry breakdown
    industry_data = pd.DataFrame({
        'industry': ['Technology', 'Healthcare', 'Finance', 'Retail', 'Education', 'Other'],
        'customers': [300, 200, 180, 150, 100, 70],
        'mrr': [15000, 12000, 10000, 8000, 5000, 3000]
    })
    
    return {
        'mrr': mrr_data,
        'plans': plan_data,
        'churn': churn_data,
        'cohort': cohort_data,
        'nps': nps_data,
        'industry': industry_data
    }


def plot_mrr_trend(data: pd.DataFrame, save_path: str = None):
    """Plot MRR trend over time."""
    fig, ax1 = plt.subplots(figsize=(14, 6))
    
    # MRR line
    ax1.fill_between(data['month'], data['mrr'], alpha=0.3, color=COLORS['primary'])
    ax1.plot(data['month'], data['mrr'], color=COLORS['primary'], linewidth=2, marker='o', markersize=4)
    ax1.set_xlabel('Month')
    ax1.set_ylabel('MRR ($)', color=COLORS['primary'])
    ax1.tick_params(axis='y', labelcolor=COLORS['primary'])
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
    
    # Customer count on secondary axis
    ax2 = ax1.twinx()
    ax2.plot(data['month'], data['customers'], color=COLORS['success'], linewidth=2, 
             linestyle='--', marker='s', markersize=4)
    ax2.set_ylabel('Customers', color=COLORS['success'])
    ax2.tick_params(axis='y', labelcolor=COLORS['success'])
    
    # Formatting
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=45)
    
    plt.title('📈 Monthly Recurring Revenue & Customer Growth', fontsize=16, fontweight='bold')
    
    # Add growth annotation
    growth = ((data['mrr'].iloc[-1] - data['mrr'].iloc[0]) / data['mrr'].iloc[0] * 100)
    ax1.annotate(f'+{growth:.0f}% Growth', 
                 xy=(data['month'].iloc[-1], data['mrr'].iloc[-1]),
                 xytext=(10, 10), textcoords='offset points',
                 fontsize=12, color=COLORS['success'], fontweight='bold')
    
    fig.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def plot_plan_distribution(data: pd.DataFrame, save_path: str = None):
    """Plot plan distribution as pie and bar charts."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Pie chart - Customers
    colors = [PLAN_COLORS.get(p.lower(), COLORS['dark']) for p in data['plan']]
    wedges, texts, autotexts = axes[0].pie(
        data['customers'], 
        labels=data['plan'],
        autopct='%1.1f%%',
        colors=colors,
        explode=[0.05, 0, 0, 0],
        shadow=True,
        startangle=90
    )
    axes[0].set_title('👥 Customer Distribution by Plan', fontsize=14, fontweight='bold')
    
    # Bar chart - MRR
    bars = axes[1].bar(data['plan'], data['mrr'], color=colors, edgecolor='white', linewidth=2)
    axes[1].set_title('💰 MRR by Plan', fontsize=14, fontweight='bold')
    axes[1].set_ylabel('MRR ($)')
    axes[1].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.1f}K'))
    
    # Add value labels on bars
    for bar, val in zip(bars, data['mrr']):
        height = bar.get_height()
        axes[1].annotate(f'${val:,.0f}',
                         xy=(bar.get_x() + bar.get_width() / 2, height),
                         ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    fig.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def plot_churn_trend(data: pd.DataFrame, save_path: str = None):
    """Plot churn rate trend with target line."""
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # Main churn line
    ax.plot(data['month'], data['churn_rate'], color=COLORS['danger'], 
            linewidth=2, marker='o', markersize=5, label='Churn Rate')
    
    # Target line
    target = 4.0
    ax.axhline(y=target, color=COLORS['success'], linestyle='--', linewidth=2, 
               label=f'Target ({target}%)')
    
    # Fill above/below target
    ax.fill_between(data['month'], data['churn_rate'], target, 
                    where=(data['churn_rate'] > target),
                    alpha=0.3, color=COLORS['danger'], interpolate=True)
    ax.fill_between(data['month'], data['churn_rate'], target, 
                    where=(data['churn_rate'] <= target),
                    alpha=0.3, color=COLORS['success'], interpolate=True)
    
    # Formatting
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=45)
    
    ax.set_xlabel('Month')
    ax.set_ylabel('Churn Rate (%)')
    ax.set_ylim(0, 12)
    ax.legend(loc='upper right')
    
    plt.title('📉 Monthly Churn Rate Trend', fontsize=16, fontweight='bold')
    
    # Add current rate annotation
    current_rate = data['churn_rate'].iloc[-1]
    status = '✅' if current_rate <= target else '⚠️'
    ax.annotate(f'{status} Current: {current_rate:.1f}%', 
                xy=(data['month'].iloc[-1], current_rate),
                xytext=(10, 10), textcoords='offset points',
                fontsize=11, fontweight='bold')
    
    fig.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def plot_cohort_retention(data: pd.DataFrame, save_path: str = None):
    """Plot cohort retention heatmap."""
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Prepare data for heatmap
    retention_cols = [col for col in data.columns if col.startswith('month_')]
    heatmap_data = data[retention_cols].values
    
    # Create heatmap
    im = ax.imshow(heatmap_data, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Retention %', rotation=270, labelpad=20)
    
    # Set labels
    ax.set_xticks(range(len(retention_cols)))
    ax.set_xticklabels([col.replace('month_', 'M') for col in retention_cols])
    ax.set_yticks(range(len(data)))
    ax.set_yticklabels(data['cohort'])
    
    ax.set_xlabel('Months Since Signup')
    ax.set_ylabel('Cohort')
    
    # Add text annotations
    for i in range(len(data)):
        for j in range(len(retention_cols)):
            value = heatmap_data[i, j]
            color = 'white' if value < 50 else 'black'
            ax.text(j, i, f'{value:.0f}%', ha='center', va='center', 
                    color=color, fontsize=10, fontweight='bold')
    
    plt.title('📊 Cohort Retention Analysis', fontsize=16, fontweight='bold')
    
    fig.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def plot_nps_distribution(data: pd.DataFrame, save_path: str = None):
    """Plot NPS score distribution with categories."""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Color bars by NPS category
    colors = []
    for score in data['score']:
        if score >= 9:
            colors.append(COLORS['success'])  # Promoters
        elif score >= 7:
            colors.append(COLORS['warning'])  # Passives
        else:
            colors.append(COLORS['danger'])   # Detractors
    
    bars = ax.bar(data['score'], data['count'], color=colors, edgecolor='white', linewidth=1.5)
    
    # Add category labels
    ax.axvline(x=6.5, color=COLORS['dark'], linestyle='--', linewidth=1, alpha=0.5)
    ax.axvline(x=8.5, color=COLORS['dark'], linestyle='--', linewidth=1, alpha=0.5)
    
    ax.text(3, ax.get_ylim()[1] * 0.9, 'Detractors\n(0-6)', ha='center', 
            fontsize=11, color=COLORS['danger'], fontweight='bold')
    ax.text(7.5, ax.get_ylim()[1] * 0.9, 'Passives\n(7-8)', ha='center', 
            fontsize=11, color=COLORS['warning'], fontweight='bold')
    ax.text(9.5, ax.get_ylim()[1] * 0.9, 'Promoters\n(9-10)', ha='center', 
            fontsize=11, color=COLORS['success'], fontweight='bold')
    
    ax.set_xlabel('NPS Score')
    ax.set_ylabel('Number of Responses')
    ax.set_xticks(range(0, 11))
    
    # Calculate NPS
    total = data['count'].sum()
    promoters = data[data['score'] >= 9]['count'].sum() / total * 100
    detractors = data[data['score'] <= 6]['count'].sum() / total * 100
    nps = promoters - detractors
    
    plt.title(f'📊 NPS Score Distribution (NPS: {nps:.0f})', fontsize=16, fontweight='bold')
    
    fig.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def plot_industry_breakdown(data: pd.DataFrame, save_path: str = None):
    """Plot industry breakdown as horizontal bar chart."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Sort by customers
    data = data.sort_values('customers', ascending=True)
    
    # Customers chart
    colors = plt.cm.Blues(np.linspace(0.3, 0.9, len(data)))
    axes[0].barh(data['industry'], data['customers'], color=colors, edgecolor='white')
    axes[0].set_xlabel('Number of Customers')
    axes[0].set_title('👥 Customers by Industry', fontsize=14, fontweight='bold')
    
    # Add value labels
    for i, (industry, customers) in enumerate(zip(data['industry'], data['customers'])):
        axes[0].annotate(f'{customers}', xy=(customers, i), xytext=(5, 0),
                         textcoords='offset points', va='center', fontsize=10)
    
    # MRR chart
    data = data.sort_values('mrr', ascending=True)
    colors = plt.cm.Greens(np.linspace(0.3, 0.9, len(data)))
    axes[1].barh(data['industry'], data['mrr'], color=colors, edgecolor='white')
    axes[1].set_xlabel('MRR ($)')
    axes[1].set_title('💰 MRR by Industry', fontsize=14, fontweight='bold')
    axes[1].xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
    
    # Add value labels
    for i, (industry, mrr) in enumerate(zip(data['industry'], data['mrr'])):
        axes[1].annotate(f'${mrr:,.0f}', xy=(mrr, i), xytext=(5, 0),
                         textcoords='offset points', va='center', fontsize=10)
    
    fig.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def create_dashboard(save_path: str = None):
    """Create a comprehensive dashboard with multiple charts."""
    data = generate_visualization_data()
    
    fig = plt.figure(figsize=(20, 16))
    fig.suptitle('📊 NimbusAI Analytics Dashboard', fontsize=20, fontweight='bold', y=0.98)
    
    # Create grid
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
    
    # 1. MRR Trend (top left, spans 2 columns)
    ax1 = fig.add_subplot(gs[0, :2])
    ax1.fill_between(data['mrr']['month'], data['mrr']['mrr'], alpha=0.3, color=COLORS['primary'])
    ax1.plot(data['mrr']['month'], data['mrr']['mrr'], color=COLORS['primary'], linewidth=2, marker='o')
    ax1.set_title('📈 MRR Trend', fontweight='bold')
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%b %y'))
    
    # 2. Plan Distribution (top right)
    ax2 = fig.add_subplot(gs[0, 2])
    colors = [PLAN_COLORS.get(p.lower(), COLORS['dark']) for p in data['plans']['plan']]
    ax2.pie(data['plans']['customers'], labels=data['plans']['plan'], autopct='%1.0f%%', 
            colors=colors, startangle=90)
    ax2.set_title('👥 Plan Distribution', fontweight='bold')
    
    # 3. Churn Trend (middle left)
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.plot(data['churn']['month'], data['churn']['churn_rate'], color=COLORS['danger'], 
             linewidth=2, marker='o')
    ax3.axhline(y=4.0, color=COLORS['success'], linestyle='--', linewidth=1.5)
    ax3.set_title('📉 Churn Rate', fontweight='bold')
    ax3.set_ylabel('Churn %')
    ax3.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
    
    # 4. NPS Distribution (middle center)
    ax4 = fig.add_subplot(gs[1, 1])
    nps_colors = [COLORS['danger'] if s <= 6 else COLORS['warning'] if s <= 8 else COLORS['success'] 
                  for s in data['nps']['score']]
    ax4.bar(data['nps']['score'], data['nps']['count'], color=nps_colors)
    ax4.set_title('😊 NPS Distribution', fontweight='bold')
    ax4.set_xlabel('Score')
    
    # 5. Industry MRR (middle right)
    ax5 = fig.add_subplot(gs[1, 2])
    industry_sorted = data['industry'].sort_values('mrr', ascending=True)
    ax5.barh(industry_sorted['industry'], industry_sorted['mrr'], color=COLORS['info'])
    ax5.set_title('🏢 MRR by Industry', fontweight='bold')
    ax5.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
    
    # 6. Cohort Heatmap (bottom, spans all columns)
    ax6 = fig.add_subplot(gs[2, :])
    retention_cols = [col for col in data['cohort'].columns if col.startswith('month_')]
    heatmap_data = data['cohort'][retention_cols].values
    im = ax6.imshow(heatmap_data, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)
    ax6.set_xticks(range(len(retention_cols)))
    ax6.set_xticklabels([col.replace('month_', 'M') for col in retention_cols])
    ax6.set_yticks(range(len(data['cohort'])))
    ax6.set_yticklabels(data['cohort']['cohort'])
    ax6.set_title('📊 Cohort Retention', fontweight='bold')
    plt.colorbar(im, ax=ax6, label='Retention %', shrink=0.5)
    
    # Add text to heatmap
    for i in range(len(data['cohort'])):
        for j in range(len(retention_cols)):
            value = heatmap_data[i, j]
            color = 'white' if value < 50 else 'black'
            ax6.text(j, i, f'{value:.0f}%', ha='center', va='center', 
                     color=color, fontsize=9)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


# ─── MAIN EXECUTION ───

def run_all_visualizations():
    """Generate all visualizations."""
    print("=" * 60)
    print("📊 NimbusAI Analytics - Generating Visualizations")
    print("=" * 60)
    
    data = generate_visualization_data()
    
    print("\n1. MRR Trend Chart...")
    plot_mrr_trend(data['mrr'])
    
    print("\n2. Plan Distribution...")
    plot_plan_distribution(data['plans'])
    
    print("\n3. Churn Trend...")
    plot_churn_trend(data['churn'])
    
    print("\n4. Cohort Retention Heatmap...")
    plot_cohort_retention(data['cohort'])
    
    print("\n5. NPS Distribution...")
    plot_nps_distribution(data['nps'])
    
    print("\n6. Industry Breakdown...")
    plot_industry_breakdown(data['industry'])
    
    print("\n7. Complete Dashboard...")
    create_dashboard()
    
    print("\n" + "=" * 60)
    print("✅ All visualizations generated successfully!")
    print("=" * 60)


if __name__ == "__main__":
    run_all_visualizations()
