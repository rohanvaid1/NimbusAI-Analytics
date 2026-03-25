"""
Python Script 1: Data Processing & ETL Pipeline
NimbusAI Analytics - Data Cleaning and Aggregations
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import re
from typing import Dict, List, Tuple, Optional

# ─── DATA LOADING ───

def load_sample_data() -> Dict[str, pd.DataFrame]:
    """
    Generate sample data matching the NimbusAI schema.
    In production, this would load from database connections.
    """
    np.random.seed(42)
    n_customers = 500
    n_subscriptions = 600
    n_usage_records = 5000
    
    # Generate Customers
    industries = ['Technology', 'Healthcare', 'Finance', 'E-commerce', 'Education', 
                  'Manufacturing', 'Retail', 'Consulting', 'Media', 'Logistics']
    company_sizes = ['small', 'medium', 'large', 'enterprise']
    countries = [('US', 'United States'), ('GB', 'United Kingdom'), ('CA', 'Canada'), 
                 ('DE', 'Germany'), ('FR', 'France'), ('AU', 'Australia'), ('JP', 'Japan')]
    signup_sources = ['organic', 'referral', 'paid_ads', 'partner', 'event']
    
    customers = pd.DataFrame({
        'customer_id': range(1, n_customers + 1),
        'company_name': [f"Company_{i}" for i in range(1, n_customers + 1)],
        'industry': np.random.choice(industries, n_customers),
        'company_size': np.random.choice(company_sizes, n_customers, p=[0.3, 0.35, 0.25, 0.1]),
        'country_code': [c[0] for c in np.random.choice(range(len(countries)), n_customers).tolist()],
        'signup_date': pd.date_range(start='2023-01-01', periods=n_customers, freq='D'),
        'signup_source': np.random.choice(signup_sources, n_customers),
        'is_active': np.random.choice([True, False], n_customers, p=[0.85, 0.15]),
        'nps_score': np.where(np.random.random(n_customers) > 0.3, 
                              np.random.randint(0, 11, n_customers), np.nan)
    })
    
    # Generate Plans
    plans = pd.DataFrame({
        'plan_id': range(1, 8),
        'plan_name': ['Free', 'Starter', 'Starter Plus', 'Professional', 
                      'Professional Plus', 'Enterprise', 'Enterprise Custom'],
        'plan_tier': ['free', 'starter', 'starter', 'professional', 
                      'professional', 'enterprise', 'enterprise'],
        'monthly_price': [0, 12, 19, 39, 59, 99, 199]
    })
    
    # Generate Subscriptions
    subscriptions = pd.DataFrame({
        'subscription_id': range(1, n_subscriptions + 1),
        'customer_id': np.random.randint(1, n_customers + 1, n_subscriptions),
        'plan_id': np.random.choice(range(1, 8), n_subscriptions, 
                                    p=[0.2, 0.25, 0.15, 0.2, 0.1, 0.07, 0.03]),
        'status': np.random.choice(['active', 'cancelled', 'past_due'], n_subscriptions, 
                                   p=[0.8, 0.15, 0.05]),
        'start_date': pd.date_range(start='2023-01-01', periods=n_subscriptions, freq='D'),
    })
    subscriptions = subscriptions.merge(plans[['plan_id', 'monthly_price']], on='plan_id')
    subscriptions['amount_usd'] = subscriptions['monthly_price']
    
    # Generate Daily Usage
    daily_usage = pd.DataFrame({
        'usage_id': range(1, n_usage_records + 1),
        'customer_id': np.random.randint(1, n_customers + 1, n_usage_records),
        'event_date': pd.date_range(start='2024-01-01', periods=n_usage_records, freq='H'),
        'active_users': np.random.randint(1, 50, n_usage_records),
        'api_calls': np.random.randint(10, 5000, n_usage_records),
        'storage_used_mb': np.random.randint(100, 10000, n_usage_records)
    })
    
    return {
        'customers': customers,
        'plans': plans,
        'subscriptions': subscriptions,
        'daily_usage': daily_usage
    }


# ─── DATA CLEANING ───

def clean_email(email: str) -> Optional[str]:
    """Clean and validate email addresses."""
    if pd.isna(email):
        return None
    email = str(email).strip().lower()
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return email
    return None


def clean_customer_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean customer data:
    - Standardize company names
    - Clean email addresses
    - Handle missing values
    - Fix data types
    """
    df = df.copy()
    
    # Clean company names
    df['company_name'] = df['company_name'].str.strip().str.title()
    
    # Standardize industry names
    industry_mapping = {
        'tech': 'Technology',
        'it': 'Technology',
        'software': 'Technology',
        'health': 'Healthcare',
        'medical': 'Healthcare',
        'fintech': 'Finance',
        'banking': 'Finance',
        'ecommerce': 'E-commerce',
        'e-comm': 'E-commerce'
    }
    df['industry'] = df['industry'].str.lower().replace(industry_mapping)
    df['industry'] = df['industry'].str.title()
    
    # Validate NPS scores (0-10)
    df.loc[~df['nps_score'].between(0, 10), 'nps_score'] = np.nan
    
    # Ensure dates are datetime
    df['signup_date'] = pd.to_datetime(df['signup_date'])
    
    # Fill missing company sizes
    df['company_size'] = df['company_size'].fillna('unknown')
    
    return df


def remove_duplicates(df: pd.DataFrame, subset: List[str], keep: str = 'first') -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Remove duplicates and return both cleaned data and duplicates.
    """
    duplicates = df[df.duplicated(subset=subset, keep=False)]
    cleaned = df.drop_duplicates(subset=subset, keep=keep)
    return cleaned, duplicates


# ─── AGGREGATIONS ───

def calculate_mrr_by_plan(subscriptions: pd.DataFrame, plans: pd.DataFrame) -> pd.DataFrame:
    """Calculate Monthly Recurring Revenue by plan tier."""
    active_subs = subscriptions[subscriptions['status'] == 'active']
    merged = active_subs.merge(plans, on='plan_id')
    
    mrr_summary = merged.groupby('plan_tier').agg({
        'subscription_id': 'count',
        'amount_usd': 'sum',
        'customer_id': 'nunique'
    }).reset_index()
    
    mrr_summary.columns = ['plan_tier', 'subscriptions', 'total_mrr', 'unique_customers']
    mrr_summary['avg_mrr_per_customer'] = mrr_summary['total_mrr'] / mrr_summary['unique_customers']
    mrr_summary['mrr_percentage'] = (mrr_summary['total_mrr'] / mrr_summary['total_mrr'].sum() * 100).round(2)
    
    return mrr_summary.sort_values('total_mrr', ascending=False)


def calculate_customer_metrics(customers: pd.DataFrame, subscriptions: pd.DataFrame) -> pd.DataFrame:
    """Calculate key customer metrics."""
    active_subs = subscriptions[subscriptions['status'] == 'active']
    
    customer_metrics = customers.merge(
        active_subs.groupby('customer_id')['amount_usd'].sum().reset_index(),
        on='customer_id',
        how='left'
    )
    customer_metrics['amount_usd'] = customer_metrics['amount_usd'].fillna(0)
    
    metrics = {
        'total_customers': len(customers),
        'active_customers': customers['is_active'].sum(),
        'churned_customers': (~customers['is_active']).sum(),
        'churn_rate': ((~customers['is_active']).sum() / len(customers) * 100).round(2),
        'total_mrr': customer_metrics['amount_usd'].sum(),
        'avg_mrr': customer_metrics[customer_metrics['amount_usd'] > 0]['amount_usd'].mean().round(2),
        'avg_nps': customers['nps_score'].mean().round(2),
        'nps_response_rate': (customers['nps_score'].notna().sum() / len(customers) * 100).round(2)
    }
    
    return pd.DataFrame([metrics])


def calculate_cohort_retention(customers: pd.DataFrame, usage: pd.DataFrame) -> pd.DataFrame:
    """Calculate cohort-based retention analysis."""
    customers['cohort_month'] = customers['signup_date'].dt.to_period('M')
    usage['usage_month'] = pd.to_datetime(usage['event_date']).dt.to_period('M')
    
    # Get first activity per customer
    user_cohorts = customers[['customer_id', 'cohort_month']].copy()
    
    # Merge with usage
    usage_cohort = usage.merge(user_cohorts, on='customer_id')
    usage_cohort['months_since_signup'] = (
        usage_cohort['usage_month'].astype(int) - usage_cohort['cohort_month'].astype(int)
    )
    
    # Count active users per cohort per month
    cohort_data = usage_cohort.groupby(['cohort_month', 'months_since_signup'])['customer_id'].nunique().reset_index()
    cohort_data.columns = ['cohort_month', 'months_since_signup', 'active_users']
    
    # Get cohort sizes
    cohort_sizes = customers.groupby('cohort_month')['customer_id'].nunique().reset_index()
    cohort_sizes.columns = ['cohort_month', 'cohort_size']
    
    # Calculate retention rate
    cohort_data = cohort_data.merge(cohort_sizes, on='cohort_month')
    cohort_data['retention_rate'] = (cohort_data['active_users'] / cohort_data['cohort_size'] * 100).round(2)
    
    return cohort_data


# ─── ETL PIPELINE ───

def run_etl_pipeline() -> Dict[str, pd.DataFrame]:
    """
    Complete ETL Pipeline:
    1. Extract - Load data
    2. Transform - Clean and aggregate
    3. Load - Return processed data
    """
    print("=" * 50)
    print("NimbusAI ETL Pipeline")
    print("=" * 50)
    
    # EXTRACT
    print("\n[1/3] Extracting data...")
    data = load_sample_data()
    print(f"  ✓ Loaded {len(data['customers'])} customers")
    print(f"  ✓ Loaded {len(data['subscriptions'])} subscriptions")
    print(f"  ✓ Loaded {len(data['daily_usage'])} usage records")
    
    # TRANSFORM
    print("\n[2/3] Transforming data...")
    
    # Clean customers
    data['customers'] = clean_customer_data(data['customers'])
    print("  ✓ Cleaned customer data")
    
    # Remove duplicates
    data['subscriptions'], dups = remove_duplicates(
        data['subscriptions'], 
        subset=['customer_id', 'plan_id', 'status']
    )
    print(f"  ✓ Removed {len(dups)} duplicate subscriptions")
    
    # Calculate aggregations
    mrr_summary = calculate_mrr_by_plan(data['subscriptions'], data['plans'])
    customer_metrics = calculate_customer_metrics(data['customers'], data['subscriptions'])
    cohort_retention = calculate_cohort_retention(data['customers'], data['daily_usage'])
    
    print("  ✓ Calculated MRR by plan")
    print("  ✓ Calculated customer metrics")
    print("  ✓ Calculated cohort retention")
    
    # LOAD
    print("\n[3/3] Loading results...")
    results = {
        'customers_cleaned': data['customers'],
        'subscriptions_cleaned': data['subscriptions'],
        'mrr_summary': mrr_summary,
        'customer_metrics': customer_metrics,
        'cohort_retention': cohort_retention
    }
    
    print("\n" + "=" * 50)
    print("ETL Pipeline Complete!")
    print("=" * 50)
    
    # Display summaries
    print("\n📊 MRR by Plan Tier:")
    print(mrr_summary.to_string(index=False))
    
    print("\n📈 Key Metrics:")
    print(customer_metrics.T.to_string(header=False))
    
    return results


# ─── MAIN EXECUTION ───

if __name__ == "__main__":
    results = run_etl_pipeline()
