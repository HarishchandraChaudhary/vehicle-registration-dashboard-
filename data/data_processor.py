"""
Data processing utilities for Vehicle Registration Dashboard
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from config import DashboardConfig
import logging

logger = logging.getLogger(__name__)

class VehicleDataProcessor:
    """Main data processing class"""
    
    def __init__(self):
        self.config = DashboardConfig()
        
    def clean_raw_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate raw vehicle registration data"""
        logger.info("Starting data cleaning process...")
        
        cleaned_df = df.copy()
        initial_rows = len(cleaned_df)
        
        # Remove rows with missing critical data
        cleaned_df = cleaned_df.dropna(subset=['date', 'category', 'manufacturer', 'registrations'])
        
        # Remove negative registration values
        cleaned_df = cleaned_df[cleaned_df['registrations'] >= 0]
        
        # Convert date column to datetime
        if not pd.api.types.is_datetime64_any_dtype(cleaned_df['date']):
            cleaned_df['date'] = pd.to_datetime(cleaned_df['date'])
        
        # Standardize category values
        cleaned_df['category'] = cleaned_df['category'].str.upper().str.strip()
        
        # Standardize manufacturer names
        cleaned_df['manufacturer'] = cleaned_df['manufacturer'].str.title().str.strip()
        
        # Remove outliers
        for category in cleaned_df['category'].unique():
            category_data = cleaned_df[cleaned_df['category'] == category]['registrations']
            mean_val = category_data.mean()
            std_val = category_data.std()
            outlier_threshold = mean_val + (3 * std_val)
            
            cleaned_df = cleaned_df[
                ~((cleaned_df['category'] == category) & 
                  (cleaned_df['registrations'] > outlier_threshold))
            ]
        
        final_rows = len(cleaned_df)
        removed_rows = initial_rows - final_rows
        logger.info(f"Data cleaning completed. Removed {removed_rows} rows ({removed_rows/initial_rows*100:.2f}%)")
        
        return cleaned_df
    
    def calculate_growth_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate YoY and QoQ growth metrics"""
        logger.info("Calculating growth metrics...")
        
        df_sorted = df.sort_values(['category', 'manufacturer', 'date']).copy()
        
        # YoY Growth
        df_sorted['prev_year_registrations'] = df_sorted.groupby(['category', 'manufacturer'])['registrations'].shift(4)
        df_sorted['yoy_growth'] = np.where(
            df_sorted['prev_year_registrations'] > 0,
            ((df_sorted['registrations'] - df_sorted['prev_year_registrations']) / 
             df_sorted['prev_year_registrations'] * 100).round(2),
            np.nan
        )
        
        # QoQ Growth
        df_sorted['prev_quarter_registrations'] = df_sorted.groupby(['category', 'manufacturer'])['registrations'].shift(1)
        df_sorted['qoq_growth'] = np.where(
            df_sorted['prev_quarter_registrations'] > 0,
            ((df_sorted['registrations'] - df_sorted['prev_quarter_registrations']) / 
             df_sorted['prev_quarter_registrations'] * 100).round(2),
            np.nan
        )
        
        # Calculate moving averages
        df_sorted['ma_4q'] = df_sorted.groupby(['category', 'manufacturer'])['registrations'].transform(
            lambda x: x.rolling(window=4, min_periods=2).mean()
        )
        
        # Calculate market share
        df_sorted = self._calculate_market_share(df_sorted)
        
        logger.info("Growth metrics calculation completed")
        return df_sorted
    
    def _calculate_market_share(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate market share for each manufacturer"""
        
        category_totals = df.groupby(['date', 'category'])['registrations'].transform('sum')
        df['market_share'] = (df['registrations'] / category_totals * 100).round(2)
        
        df['prev_market_share'] = df.groupby(['category', 'manufacturer'])['market_share'].shift(1)
        df['market_share_change'] = (df['market_share'] - df['prev_market_share']).round(2)
        
        return df
