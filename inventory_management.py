"""
Car Showroom Management System - Inventory Management
This module provides advanced inventory management functionality.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from car_models import CarInventory, SalesManager, CustomerManager


class InventoryAnalytics:
    """Advanced analytics for car inventory management."""
    
    def __init__(self, inventory: CarInventory, sales: SalesManager):
        self.inventory = inventory
        self.sales = sales
    
    def get_inventory_summary(self) -> Dict:
        """Get comprehensive inventory summary."""
        df = self.inventory.cars_df
        
        if df.empty:
            return {
                'total_cars': 0,
                'available_cars': 0,
                'sold_cars': 0,
                'reserved_cars': 0,
                'maintenance_cars': 0,
                'total_value': 0.0,
                'average_price': 0.0,
                'newest_year': 0,
                'oldest_year': 0
            }
        
        status_counts = df['status'].value_counts()
        
        return {
            'total_cars': len(df),
            'available_cars': status_counts.get('available', 0),
            'sold_cars': status_counts.get('sold', 0),
            'reserved_cars': status_counts.get('reserved', 0),
            'maintenance_cars': status_counts.get('maintenance', 0),
            'total_value': df['price'].sum(),
            'average_price': df['price'].mean(),
            'newest_year': df['year'].max(),
            'oldest_year': df['year'].min()
        }
    
    def get_inventory_by_make(self) -> pd.DataFrame:
        """Get inventory grouped by car make."""
        df = self.inventory.cars_df
        if df.empty:
            return pd.DataFrame()
        
        return df.groupby('make').agg({
            'car_id': 'count',
            'price': ['mean', 'min', 'max', 'sum'],
            'year': ['mean', 'min', 'max']
        }).round(2)
    
    def get_price_analysis(self) -> Dict:
        """Analyze price distribution and statistics."""
        df = self.inventory.cars_df
        if df.empty:
            return {}
        
        prices = df['price']
        return {
            'mean_price': prices.mean(),
            'median_price': prices.median(),
            'std_price': prices.std(),
            'min_price': prices.min(),
            'max_price': prices.max(),
            'price_quartiles': {
                'Q1': prices.quantile(0.25),
                'Q2': prices.quantile(0.50),
                'Q3': prices.quantile(0.75)
            }
        }
    
    def get_aging_inventory(self, days_threshold: int = 90) -> pd.DataFrame:
        """Get cars that have been in inventory for more than threshold days."""
        df = self.inventory.cars_df
        if df.empty:
            return pd.DataFrame()
        
        cutoff_date = datetime.now() - timedelta(days=days_threshold)
        aging_cars = df[df['date_added'] < cutoff_date]
        
        if not aging_cars.empty:
            aging_cars = aging_cars.copy()
            aging_cars['days_in_inventory'] = (datetime.now() - aging_cars['date_added']).dt.days
        
        return aging_cars
    
    def get_fast_moving_models(self, days: int = 30) -> pd.DataFrame:
        """Identify fast-moving car models based on recent sales."""
        recent_sales = self.sales.get_sales_by_date_range(
            datetime.now().date() - timedelta(days=days),
            datetime.now().date()
        )
        
        if recent_sales.empty:
            return pd.DataFrame()
        
        # Join with inventory to get car details
        sales_with_cars = recent_sales.merge(
            self.inventory.cars_df[['car_id', 'make', 'model']],
            on='car_id',
            how='left'
        )
        
        return sales_with_cars.groupby(['make', 'model']).agg({
            'sale_id': 'count',
            'final_price': ['mean', 'sum']
        }).round(2)


class ReportGenerator:
    """Generate various reports for the showroom."""
    
    def __init__(self, inventory: CarInventory, sales: SalesManager, customers: CustomerManager):
        self.inventory = inventory
        self.sales = sales
        self.customers = customers
        self.analytics = InventoryAnalytics(inventory, sales)
    
    def generate_daily_report(self, target_date: datetime = None) -> Dict:
        """Generate daily sales and inventory report."""
        if target_date is None:
            target_date = datetime.now()
        
        # Sales for the day
        daily_sales = self.sales.sales_df[
            self.sales.sales_df['sale_date'].dt.date == target_date.date()
        ]
        
        # New customers registered today
        new_customers = self.customers.customers_df[
            self.customers.customers_df['date_registered'].dt.date == target_date.date()
        ]
        
        # New cars added today
        new_cars = self.inventory.cars_df[
            self.inventory.cars_df['date_added'].dt.date == target_date.date()
        ]
        
        return {
            'date': target_date.date(),
            'sales_count': len(daily_sales),
            'sales_revenue': daily_sales['final_price'].sum() if not daily_sales.empty else 0,
            'new_customers': len(new_customers),
            'new_cars_added': len(new_cars),
            'inventory_summary': self.analytics.get_inventory_summary()
        }
    
    def generate_monthly_report(self, year: int, month: int) -> Dict:
        """Generate monthly performance report."""
        start_date = datetime(year, month, 1).date()
        
        # Calculate end date of the month
        if month == 12:
            end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            end_date = datetime(year, month + 1, 1).date() - timedelta(days=1)
        
        monthly_sales = self.sales.get_sales_by_date_range(start_date, end_date)
        
        # Top selling models
        if not monthly_sales.empty:
            sales_with_cars = monthly_sales.merge(
                self.inventory.cars_df[['car_id', 'make', 'model']],
                on='car_id',
                how='left'
            )
            top_models = sales_with_cars.groupby(['make', 'model']).size().sort_values(ascending=False).head(5)
        else:
            top_models = pd.Series()
        
        return {
            'period': f"{year}-{month:02d}",
            'total_sales': len(monthly_sales),
            'total_revenue': monthly_sales['final_price'].sum() if not monthly_sales.empty else 0,
            'average_sale_price': monthly_sales['final_price'].mean() if not monthly_sales.empty else 0,
            'top_selling_models': top_models.to_dict(),
            'total_commission': monthly_sales['commission'].sum() if not monthly_sales.empty else 0
        }
    
    def generate_inventory_valuation_report(self) -> Dict:
        """Generate detailed inventory valuation report."""
        df = self.inventory.cars_df
        
        if df.empty:
            return {'message': 'No inventory data available'}
        
        # Group by category
        category_summary = df.groupby('category').agg({
            'car_id': 'count',
            'price': ['sum', 'mean', 'min', 'max']
        }).round(2)
        
        # Group by year
        year_summary = df.groupby('year').agg({
            'car_id': 'count',
            'price': ['sum', 'mean']
        }).round(2)
        
        # Status summary
        status_summary = df.groupby('status').agg({
            'car_id': 'count',
            'price': 'sum'
        }).round(2)
        
        return {
            'total_inventory_value': df['price'].sum(),
            'total_cars': len(df),
            'category_breakdown': category_summary.to_dict(),
            'year_breakdown': year_summary.to_dict(),
            'status_breakdown': status_summary.to_dict(),
            'price_statistics': self.analytics.get_price_analysis()
        }


class InventoryOptimizer:
    """Optimize inventory management with recommendations."""
    
    def __init__(self, inventory: CarInventory, sales: SalesManager):
        self.inventory = inventory
        self.sales = sales
        self.analytics = InventoryAnalytics(inventory, sales)
    
    def get_reorder_recommendations(self) -> List[Dict]:
        """Recommend which car models to reorder based on sales velocity."""
        # Analyze sales in the last 60 days
        recent_sales = self.sales.get_sales_by_date_range(
            datetime.now().date() - timedelta(days=60),
            datetime.now().date()
        )
        
        if recent_sales.empty:
            return []
        
        # Get current inventory counts by model
        current_inventory = self.inventory.cars_df[
            self.inventory.cars_df['status'] == 'available'
        ].groupby(['make', 'model']).size()
        
        # Get sales velocity by model
        sales_with_cars = recent_sales.merge(
            self.inventory.cars_df[['car_id', 'make', 'model']],
            on='car_id',
            how='left'
        )
        
        sales_velocity = sales_with_cars.groupby(['make', 'model']).size() / 60  # sales per day
        
        recommendations = []
        for (make, model), velocity in sales_velocity.items():
            current_stock = current_inventory.get((make, model), 0)
            days_of_stock = current_stock / velocity if velocity > 0 else float('inf')
            
            if days_of_stock < 30:  # Less than 30 days of stock
                recommendations.append({
                    'make': make,
                    'model': model,
                    'current_stock': current_stock,
                    'daily_sales_velocity': round(velocity, 2),
                    'days_of_stock_remaining': round(days_of_stock, 1),
                    'recommended_order_quantity': max(1, int(velocity * 60))  # 60 days worth
                })
        
        return sorted(recommendations, key=lambda x: x['days_of_stock_remaining'])
    
    def get_pricing_recommendations(self) -> List[Dict]:
        """Recommend pricing adjustments for slow-moving inventory."""
        aging_inventory = self.analytics.get_aging_inventory(days_threshold=60)
        
        if aging_inventory.empty:
            return []
        
        recommendations = []
        for _, car in aging_inventory.iterrows():
            days_in_inventory = car['days_in_inventory']
            
            # Calculate recommended discount based on age
            if days_in_inventory > 120:
                discount_percent = 15
            elif days_in_inventory > 90:
                discount_percent = 10
            else:
                discount_percent = 5
            
            recommended_price = car['price'] * (1 - discount_percent / 100)
            
            recommendations.append({
                'car_id': car['car_id'],
                'make': car['make'],
                'model': car['model'],
                'year': car['year'],
                'current_price': car['price'],
                'days_in_inventory': days_in_inventory,
                'recommended_discount_percent': discount_percent,
                'recommended_price': round(recommended_price, 2),
                'potential_savings': round(car['price'] - recommended_price, 2)
            })
        
        return sorted(recommendations, key=lambda x: x['days_in_inventory'], reverse=True)