"""
Sample data generator for Vehicle Registration Dashboard
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from config import DashboardConfig
import logging

logger = logging.getLogger(__name__)

class VehicleSampleDataGenerator:
    """Generate realistic sample vehicle registration data"""
    
    def __init__(self, seed: int = 42):
        self.config = DashboardConfig()
        self.seed = seed
        np.random.seed(seed)
        
        self.categories = self.config.VEHICLE_CATEGORIES
        self.manufacturers = self.config.MANUFACTURERS
        self.base_volumes = self.config.BASE_VOLUMES
        self.market_shares = self.config.MARKET_SHARES
        self.growth_config = self.config.GROWTH_CONFIG
        
    def generate_comprehensive_dataset(self, 
                                     start_date: str = None, 
                                     end_date: str = None, 
                                     frequency: str = 'Q') -> pd.DataFrame:
        """Generate comprehensive vehicle registration dataset"""
        
        start_date = start_date or self.config.DATA_CONFIG['start_date']
        end_date = end_date or self.config.DATA_CONFIG['end_date']
        
        dates = pd.date_range(start=start_date, end=end_date, freq=frequency)
        
        data = []
        
        for date in dates:
            year = date.year
            quarter = date.quarter
            
            growth_multipliers = self._get_growth_multipliers(year)
            
            for category in self.categories:
                seasonal_factor = self._get_seasonal_factor(quarter)
                
                base_quarterly = self.base_volumes[category] / 4
                total_volume = int(
                    base_quarterly * 
                    growth_multipliers[category] * 
                    seasonal_factor
                )
                
                manufacturer_data = self._generate_manufacturer_data(
                    category, total_volume, date, year, quarter
                )
                data.extend(manufacturer_data)
        
        df = pd.DataFrame(data)
        df = self._add_derived_columns(df)
        df = self._add_realistic_variations(df)
        
        logger.info(f"Generated {len(df)} records across {len(dates)} time periods")
        
        return df
    
    def _get_growth_multipliers(self, year: int) -> dict:
        """Get growth multipliers based on year"""
        post_covid_year = self.growth_config['post_covid_year']
        
        if year >= post_covid_year:
            growth_params = self.growth_config['growth_multipliers']['post_covid']
        else:
            growth_params = self.growth_config['growth_multipliers']['covid_period']
        
        multipliers = {}
        for category in self.categories:
            mean = growth_params[category]['mean']
            std = growth_params[category]['std']
            multipliers[category] = max(0.5, np.random.normal(mean, std))
        
        return multipliers
    
    def _get_seasonal_factor(self, quarter: int) -> float:
        """Get seasonal adjustment factor"""
        seasonal_config = self.growth_config['seasonal_factors']
        
        if quarter in seasonal_config['strong_quarters']:
            return seasonal_config['strong_factor']
        else:
            return seasonal_config['weak_factor']
    
    def _generate_manufacturer_data(self, category: str, total_volume: int, 
                                  date: datetime, year: int, quarter: int) -> list:
        """Generate data for all manufacturers in a category"""
        
        manufacturer_list = self.manufacturers[category]
        market_shares = self.market_shares[category].copy()
        
        volatility = self.growth_config['market_share_volatility']
        market_shares = np.array(market_shares) * (1 + np.random.normal(0, volatility, len(market_shares)))
        market_shares = np.maximum(market_shares, 0)
        market_shares = market_shares / market_shares.sum()
        
        manufacturer_data = []
        
        for i, manufacturer in enumerate(manufacturer_list):
            if i < len(market_shares):
                volume = int(total_volume * market_shares[i])
                
                manufacturer_data.append({
                    'date': date,
                    'year': year,
                    'quarter': f'Q{quarter}',
                    'category': category,
                    'manufacturer': manufacturer,
                    'registrations': max(0, volume)
                })
        
        return manufacturer_data
    
    def _add_derived_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add derived columns to the dataset"""
        
        df['year_quarter'] = df['year'].astype(str) + '-' + df['quarter']
        df['month'] = df['date'].dt.month
        df['quarter_num'] = df['date'].dt.quarter
        
        return df
    
    def _add_realistic_variations(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add realistic variations and noise"""
        
        df['registrations'] = df['registrations'] + np.random.normal(0, df['registrations'] * 0.02).astype(int)
        df['registrations'] = np.maximum(df['registrations'], 0)
        
        spike_probability = 0.05
        spike_mask = np.random.random(len(df)) < spike_probability
        df.loc[spike_mask, 'registrations'] *= np.random.uniform(1.2, 1.5, spike_mask.sum())
        df['registrations'] = df['registrations'].astype(int)
        
        return df
