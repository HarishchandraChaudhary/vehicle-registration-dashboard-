"""
Configuration settings for Vehicle Registration Dashboard
"""

import os
from datetime import datetime, timedelta

class DashboardConfig:
    """Main configuration class for the dashboard"""
    
    # Application Settings
    APP_NAME = "Vehicle Registration Dashboard"
    APP_VERSION = "1.0.0"
    APP_DESCRIPTION = "Investor Intelligence Platform for Indian Vehicle Registration Analysis"
    
    # Streamlit Configuration
    STREAMLIT_CONFIG = {
        'page_title': "Vehicle Registration Dashboard",
        'page_icon': "🚗",
        'layout': "wide",
        'initial_sidebar_state': "expanded"
    }
    
    # Data Configuration
    DATA_CONFIG = {
        'start_date': '2020-01-01',
        'end_date': '2024-12-31',
        'frequency': 'Q',
        'random_seed': 42,
        'cache_ttl': 3600,
    }
    
    # Vehicle Categories and Manufacturers
    VEHICLE_CATEGORIES = ['2W', '3W', '4W']
    
    MANUFACTURERS = {
        '2W': ['Hero MotoCorp', 'Honda', 'Bajaj', 'TVS', 'Royal Enfield', 'Yamaha'],
        '3W': ['Bajaj', 'Mahindra', 'Piaggio', 'TVS', 'Force Motors'],
        '4W': ['Maruti Suzuki', 'Hyundai', 'Tata Motors', 'Mahindra', 'Kia', 'Honda Cars']
    }
    
    # Base Annual Volumes (in units)
    BASE_VOLUMES = {
        '2W': 4500000,  # 45 lakh annually
        '3W': 650000,   # 6.5 lakh annually
        '4W': 3200000   # 32 lakh annually
    }
    
    # Market Share Distribution
    MARKET_SHARES = {
        '2W': [0.35, 0.25, 0.15, 0.12, 0.08, 0.05],
        '3W': [0.45, 0.25, 0.15, 0.10, 0.05],
        '4W': [0.42, 0.18, 0.14, 0.12, 0.08, 0.06]
    }
    
    # Growth Parameters
    GROWTH_CONFIG = {
        'post_covid_year': 2022,
        'growth_multipliers': {
            'post_covid': {
                '2W': {'mean': 0.95, 'std': 0.05},
                '3W': {'mean': 1.02, 'std': 0.08},
                '4W': {'mean': 1.08, 'std': 0.06}
            },
            'covid_period': {
                '2W': {'mean': 0.92, 'std': 0.08},
                '3W': {'mean': 0.88, 'std': 0.12},
                '4W': {'mean': 0.85, 'std': 0.10}
            }
        },
        'seasonal_factors': {
            'strong_quarters': [1, 4],
            'strong_factor': 1.1,
            'weak_factor': 0.95
        },
        'market_share_volatility': 0.1
    }
    
    # Performance Thresholds
    PERFORMANCE_THRESHOLDS = {
        'growth_categories': {
            'excellent': 10,
            'good': 5,
            'moderate': 0,
            'concern': -5,
            'alert': float('-inf')
        },
        'market_health': {
            'healthy': 5,
            'stable': 0,
            'declining': float('-inf')
        }
    }
    
    # Feature Flags
    FEATURE_FLAGS = {
        'enable_real_data_fetch': False,
        'enable_advanced_charts': True,
        'enable_export_excel': True,
        'enable_regional_analysis': False
    }
