"""
Python Script 2: Statistical Analysis
NimbusAI Analytics - Churn Analysis, Cohort Analysis, Statistical Testing
"""

import pandas as pd
import numpy as np
from scipy import stats
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

# ─── DATA GENERATION ───

def generate_analysis_data() -> Dict[str, pd.DataFrame]:
    """Generate sample data for analysis."""
    np.random.seed(42)
    n_customers = 1000
    
    # Customer data with churn indicators
    customers = pd.DataFrame({
        'customer_id': range(1, n_customers + 1),
        'signup_date': pd.date_range(start='2023-01-01', periods=n_customers, freq='D'),
        'plan_tier': np.random.choice(['free', 'starter', 'professional', 'enterprise'], 
                                       n_customers, p=[0.25, 0.35, 0.3, 0.1]),
        'mrr': np.random.choice([0, 12, 39, 99], n_customers, p=[0.25, 0.35, 0.3, 0.1]),
        'industry': np.random.choice(['Tech', 'Healthcare', 'Finance', 'Retail', 'Education'], n_customers),
        'company_size': np.random.choice(['small', 'medium', 'large', 'enterprise'], 
                                          n_customers, p=[0.4, 0.3, 0.2, 0.1]),
        'days_since_last_login': np.random.exponential(scale=15, size=n_customers).astype(int),
        'total_sessions': np.random.poisson(lam=50, size=n_customers),
        'support_tickets': np.random.poisson(lam=3, size=n_customers),
        'nps_score': np.clip(np.random.normal(loc=7, scale=2, size=n_customers), 0, 10).round(0),
        'feature_adoption_rate': np.random.beta(a=2, b=2, size=n_customers).round(2),
        'is_churned': np.random.choice([True, False], n_customers, p=[0.15, 0.85])
    })
    
    # Adjust churn based on factors
    churn_probability = (
        (customers['days_since_last_login'] > 30) * 0.3 +
        (customers['support_tickets'] > 5) * 0.2 +
        (customers['nps_score'] < 5) * 0.25 +
        (customers['feature_adoption_rate'] < 0.3) * 0.15 +
        (customers['plan_tier'] == 'free') * 0.1
    )
    customers['is_churned'] = np.random.random(n_customers) < churn_probability
    customers['churned_date'] = np.where(
        customers['is_churned'],
        customers['signup_date'] + pd.to_timedelta(np.random.randint(30, 365, n_customers), unit='D'),
        pd.NaT
    )
    
    return {'customers': customers}


# ─── CHURN ANALYSIS ───

def analyze_churn_factors(df: pd.DataFrame) -> Dict:
    """
    Comprehensive churn factor analysis.
    Identifies key predictors of customer churn.
    """
    print("=" * 60)
    print("🔍 CHURN FACTOR ANALYSIS")
    print("=" * 60)
    
    results = {}
    
    # 1. Overall Churn Rate
    churn_rate = df['is_churned'].mean() * 100
    results['overall_churn_rate'] = churn_rate
    print(f"\n📊 Overall Churn Rate: {churn_rate:.2f}%")
    
    # 2. Churn by Plan Tier
    print("\n📈 Churn Rate by Plan Tier:")
    churn_by_plan = df.groupby('plan_tier')['is_churned'].agg(['mean', 'count']).round(4)
    churn_by_plan.columns = ['churn_rate', 'customer_count']
    churn_by_plan['churn_rate'] = churn_by_plan['churn_rate'] * 100
    print(churn_by_plan.to_string())
    results['churn_by_plan'] = churn_by_plan
    
    # 3. Churn by Company Size
    print("\n📈 Churn Rate by Company Size:")
    churn_by_size = df.groupby('company_size')['is_churned'].agg(['mean', 'count']).round(4)
    churn_by_size.columns = ['churn_rate', 'customer_count']
    churn_by_size['churn_rate'] = churn_by_size['churn_rate'] * 100
    print(churn_by_size.to_string())
    results['churn_by_size'] = churn_by_size
    
    # 4. Chi-Square Test: Plan Tier vs Churn
    print("\n📊 Statistical Test: Plan Tier vs Churn")
    contingency = pd.crosstab(df['plan_tier'], df['is_churned'])
    chi2, p_value, dof, expected = stats.chi2_contingency(contingency)
    print(f"  Chi-Square Statistic: {chi2:.4f}")
    print(f"  P-Value: {p_value:.4f}")
    print(f"  Significant: {'Yes ✓' if p_value < 0.05 else 'No ✗'}")
    results['chi2_plan_tier'] = {'chi2': chi2, 'p_value': p_value}
    
    # 5. T-Test: NPS Score (Churned vs Retained)
    print("\n📊 Statistical Test: NPS Score (Churned vs Retained)")
    churned_nps = df[df['is_churned']]['nps_score']
    retained_nps = df[~df['is_churned']]['nps_score']
    t_stat, p_value = stats.ttest_ind(churned_nps, retained_nps)
    print(f"  Churned Mean NPS: {churned_nps.mean():.2f}")
    print(f"  Retained Mean NPS: {retained_nps.mean():.2f}")
    print(f"  T-Statistic: {t_stat:.4f}")
    print(f"  P-Value: {p_value:.4f}")
    print(f"  Significant: {'Yes ✓' if p_value < 0.05 else 'No ✗'}")
    results['ttest_nps'] = {'t_stat': t_stat, 'p_value': p_value}
    
    # 6. Correlation Analysis
    print("\n📊 Correlation with Churn:")
    numeric_cols = ['days_since_last_login', 'total_sessions', 'support_tickets', 
                    'nps_score', 'feature_adoption_rate', 'mrr']
    correlations = df[numeric_cols + ['is_churned']].corr()['is_churned'].drop('is_churned').sort_values()
    for col, corr in correlations.items():
        indicator = "↑" if corr > 0 else "↓"
        print(f"  {col}: {corr:.4f} {indicator}")
    results['correlations'] = correlations.to_dict()
    
    return results


def calculate_customer_lifetime_value(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate Customer Lifetime Value (CLV) using historical data.
    """
    print("\n" + "=" * 60)
    print("💰 CUSTOMER LIFETIME VALUE ANALYSIS")
    print("=" * 60)
    
    # Calculate average lifetime in months
    df['lifetime_months'] = np.where(
        df['is_churned'],
        (df['churned_date'] - df['signup_date']).dt.days / 30,
        (datetime.now() - df['signup_date']).dt.days / 30
    )
    
    # CLV = MRR * Average Lifetime
    df['clv'] = df['mrr'] * df['lifetime_months']
    
    # Summary by plan
    clv_summary = df.groupby('plan_tier').agg({
        'mrr': 'mean',
        'lifetime_months': 'mean',
        'clv': ['mean', 'sum'],
        'customer_id': 'count'
    }).round(2)
    clv_summary.columns = ['avg_mrr', 'avg_lifetime_months', 'avg_clv', 'total_clv', 'customers']
    
    print("\n📊 CLV by Plan Tier:")
    print(clv_summary.to_string())
    
    # Total CLV
    print(f"\n💵 Total Portfolio CLV: ${df['clv'].sum():,.2f}")
    print(f"📊 Average CLV: ${df['clv'].mean():,.2f}")
    
    return clv_summary


def calculate_health_scores(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate customer health scores based on multiple factors.
    """
    print("\n" + "=" * 60)
    print("🏥 CUSTOMER HEALTH SCORE ANALYSIS")
    print("=" * 60)
    
    df = df.copy()
    
    # Normalize factors to 0-100 scale
    df['engagement_score'] = np.clip(
        (1 - df['days_since_last_login'] / df['days_since_last_login'].max()) * 100, 0, 100
    )
    df['activity_score'] = np.clip(
        df['total_sessions'] / df['total_sessions'].max() * 100, 0, 100
    )
    df['adoption_score'] = df['feature_adoption_rate'] * 100
    df['nps_normalized'] = df['nps_score'] * 10
    df['support_score'] = np.clip(100 - df['support_tickets'] * 10, 0, 100)
    
    # Weighted health score
    df['health_score'] = (
        df['engagement_score'] * 0.25 +
        df['activity_score'] * 0.20 +
        df['adoption_score'] * 0.20 +
        df['nps_normalized'] * 0.20 +
        df['support_score'] * 0.15
    ).round(1)
    
    # Categorize
    df['health_status'] = pd.cut(
        df['health_score'],
        bins=[0, 40, 60, 80, 100],
        labels=['Critical', 'At Risk', 'Healthy', 'Champion']
    )
    
    # Summary
    health_summary = df.groupby('health_status').agg({
        'customer_id': 'count',
        'mrr': 'sum',
        'is_churned': 'mean'
    }).round(2)
    health_summary.columns = ['customers', 'total_mrr', 'churn_rate']
    health_summary['churn_rate'] = (health_summary['churn_rate'] * 100).round(1)
    
    print("\n📊 Health Score Distribution:")
    print(health_summary.to_string())
    
    # At-risk revenue
    at_risk_mrr = df[df['health_status'].isin(['Critical', 'At Risk'])]['mrr'].sum()
    print(f"\n⚠️ Revenue at Risk (Critical + At Risk): ${at_risk_mrr:,.2f}/month")
    
    return df[['customer_id', 'health_score', 'health_status', 'mrr']]


# ─── COHORT ANALYSIS ───

def perform_cohort_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Perform cohort-based analysis.
    """
    print("\n" + "=" * 60)
    print("📅 COHORT ANALYSIS")
    print("=" * 60)
    
    # Create cohort based on signup month
    df['cohort'] = df['signup_date'].dt.to_period('M')
    
    # Cohort summary
    cohort_summary = df.groupby('cohort').agg({
        'customer_id': 'count',
        'mrr': 'sum',
        'is_churned': 'mean',
        'nps_score': 'mean'
    }).round(2)
    cohort_summary.columns = ['customers', 'total_mrr', 'churn_rate', 'avg_nps']
    cohort_summary['churn_rate'] = (cohort_summary['churn_rate'] * 100).round(1)
    
    print("\n📊 Monthly Cohort Summary (last 12 months):")
    print(cohort_summary.tail(12).to_string())
    
    # Calculate retention
    total_acquired = cohort_summary['customers'].sum()
    total_retained = df[~df['is_churned']].shape[0]
    overall_retention = (total_retained / total_acquired * 100).round(2)
    
    print(f"\n📈 Overall Retention Rate: {overall_retention}%")
    
    return cohort_summary


# ─── STATISTICAL TESTING ───

def perform_ab_test_analysis():
    """
    Simulate and analyze A/B test results.
    """
    print("\n" + "=" * 60)
    print("🧪 A/B TEST ANALYSIS")
    print("=" * 60)
    
    np.random.seed(42)
    
    # Simulate A/B test data
    n_control = 1000
    n_treatment = 1000
    
    control_conversions = np.random.binomial(n=1, p=0.10, size=n_control)
    treatment_conversions = np.random.binomial(n=1, p=0.12, size=n_treatment)
    
    control_rate = control_conversions.mean()
    treatment_rate = treatment_conversions.mean()
    
    print("\n📊 Test Results:")
    print(f"  Control Group (n={n_control}): {control_rate*100:.2f}% conversion")
    print(f"  Treatment Group (n={n_treatment}): {treatment_rate*100:.2f}% conversion")
    print(f"  Lift: {((treatment_rate - control_rate) / control_rate * 100):.2f}%")
    
    # Two-proportion z-test
    n1, n2 = n_control, n_treatment
    p1, p2 = control_rate, treatment_rate
    p_pooled = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = np.sqrt(p_pooled * (1 - p_pooled) * (1/n1 + 1/n2))
    z_stat = (p2 - p1) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z_stat)))
    
    print("\n📊 Statistical Significance:")
    print(f"  Z-Statistic: {z_stat:.4f}")
    print(f"  P-Value: {p_value:.4f}")
    print(f"  Significant at 95%: {'Yes ✓' if p_value < 0.05 else 'No ✗'}")
    print(f"  Significant at 99%: {'Yes ✓' if p_value < 0.01 else 'No ✗'}")
    
    # Confidence interval
    ci_low = (p2 - p1) - 1.96 * se
    ci_high = (p2 - p1) + 1.96 * se
    print(f"\n📊 95% Confidence Interval for Lift: [{ci_low*100:.2f}%, {ci_high*100:.2f}%]")
    
    return {
        'control_rate': control_rate,
        'treatment_rate': treatment_rate,
        'z_stat': z_stat,
        'p_value': p_value,
        'significant': p_value < 0.05
    }


# ─── MAIN EXECUTION ───

def run_full_analysis():
    """Run complete statistical analysis."""
    print("\n" + "=" * 70)
    print("        NIMBUSAI ANALYTICS - STATISTICAL ANALYSIS REPORT")
    print("=" * 70)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Generate data
    data = generate_analysis_data()
    df = data['customers']
    
    # Run analyses
    churn_results = analyze_churn_factors(df)
    clv_results = calculate_customer_lifetime_value(df)
    health_results = calculate_health_scores(df)
    cohort_results = perform_cohort_analysis(df)
    ab_results = perform_ab_test_analysis()
    
    print("\n" + "=" * 70)
    print("                    ANALYSIS COMPLETE")
    print("=" * 70)
    
    return {
        'churn': churn_results,
        'clv': clv_results,
        'health': health_results,
        'cohort': cohort_results,
        'ab_test': ab_results
    }


if __name__ == "__main__":
    results = run_full_analysis()
