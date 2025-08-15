"""
Helper functions for Vehicle Registration Dashboard
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def format_number(num):
    """Format numbers for display"""
    if num >= 1000000:
        return f"{num/1000000:.1f}M"
    elif num >= 1000:
        return f"{num/1000:.1f}K"
    else:
        return str(num)

def calculate_percentage_change(current, previous):
    """Calculate percentage change between two values"""
    if previous == 0:
        return 0
    return ((current - previous) / previous) * 100

def get_quarter_from_date(date):
    """Get quarter string from date"""
    quarter = (date.month - 1) // 3 + 1
    return f"Q{quarter}"

def validate_data_quality(df):
    """Validate data quality and return report"""
    quality_report = {
        'total_rows': len(df),
        'missing_values': df.isnull().sum().to_dict(),
        'duplicate_rows': df.duplicated().sum(),
        'data_types': df.dtypes.astype(str).to_dict()
    }
    
    return quality_report

def create_date_range_options():
    """Create predefined date range options"""
    end_date = datetime.now().date()
    
    return {
        "Last 30 Days": (end_date - timedelta(days=30), end_date),
        "Last Quarter": (end_date - timedelta(days=90), end_date),
        "Last 6 Months": (end_date - timedelta(days=180), end_date),
        "Last Year": (end_date - timedelta(days=365), end_date),
        "Year to Date": (datetime(end_date.year, 1, 1).date(), end_date)
    }
