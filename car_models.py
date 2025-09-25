"""
Car Showroom Management System - Data Models
This module contains the core data structures for managing car inventory, sales, and customers.
"""

import pandas as pd
import numpy as np
from datetime import datetime, date
from typing import Dict, List, Optional, Union
import json


class CarInventory:
    """Class to manage car inventory using pandas DataFrame."""
    
    def __init__(self):
        """Initialize empty car inventory."""
        self.cars_df = pd.DataFrame(columns=[
            'car_id', 'make', 'model', 'year', 'color', 'engine_type',
            'transmission', 'fuel_type', 'mileage', 'price', 'status',
            'date_added', 'vin', 'category'
        ])
        self.next_id = 1
    
    def add_car(self, make: str, model: str, year: int, color: str, 
                engine_type: str, transmission: str, fuel_type: str,
                mileage: int, price: float, vin: str, category: str = 'sedan') -> int:
        """Add a new car to inventory."""
        car_data = {
            'car_id': self.next_id,
            'make': make,
            'model': model,
            'year': year,
            'color': color,
            'engine_type': engine_type,
            'transmission': transmission,
            'fuel_type': fuel_type,
            'mileage': mileage,
            'price': price,
            'status': 'available',
            'date_added': datetime.now(),
            'vin': vin,
            'category': category
        }
        
        # Use pd.concat instead of append (deprecated)
        new_row = pd.DataFrame([car_data])
        self.cars_df = pd.concat([self.cars_df, new_row], ignore_index=True)
        
        car_id = self.next_id
        self.next_id += 1
        return car_id
    
    def remove_car(self, car_id: int) -> bool:
        """Remove a car from inventory."""
        if car_id in self.cars_df['car_id'].values:
            self.cars_df = self.cars_df[self.cars_df['car_id'] != car_id]
            return True
        return False
    
    def update_car_status(self, car_id: int, status: str) -> bool:
        """Update car status (available, sold, reserved, maintenance)."""
        if car_id in self.cars_df['car_id'].values:
            self.cars_df.loc[self.cars_df['car_id'] == car_id, 'status'] = status
            return True
        return False
    
    def search_cars(self, **kwargs) -> pd.DataFrame:
        """Search cars by various criteria."""
        result = self.cars_df.copy()
        
        for key, value in kwargs.items():
            if key in self.cars_df.columns and value is not None:
                if isinstance(value, str):
                    result = result[result[key].str.contains(value, case=False, na=False)]
                else:
                    result = result[result[key] == value]
        
        return result
    
    def get_available_cars(self) -> pd.DataFrame:
        """Get all available cars."""
        return self.cars_df[self.cars_df['status'] == 'available']
    
    def get_car_by_id(self, car_id: int) -> Optional[pd.Series]:
        """Get specific car by ID."""
        car = self.cars_df[self.cars_df['car_id'] == car_id]
        return car.iloc[0] if not car.empty else None


class SalesManager:
    """Class to manage sales transactions using pandas DataFrame."""
    
    def __init__(self):
        """Initialize empty sales records."""
        self.sales_df = pd.DataFrame(columns=[
            'sale_id', 'car_id', 'customer_id', 'sale_date', 'sale_price',
            'discount', 'final_price', 'payment_method', 'salesperson',
            'commission', 'notes'
        ])
        self.next_sale_id = 1
    
    def record_sale(self, car_id: int, customer_id: int, sale_price: float,
                   discount: float = 0.0, payment_method: str = 'cash',
                   salesperson: str = '', notes: str = '') -> int:
        """Record a new car sale."""
        final_price = sale_price - discount
        commission = final_price * 0.05  # 5% commission
        
        sale_data = {
            'sale_id': self.next_sale_id,
            'car_id': car_id,
            'customer_id': customer_id,
            'sale_date': datetime.now(),
            'sale_price': sale_price,
            'discount': discount,
            'final_price': final_price,
            'payment_method': payment_method,
            'salesperson': salesperson,
            'commission': commission,
            'notes': notes
        }
        
        new_row = pd.DataFrame([sale_data])
        self.sales_df = pd.concat([self.sales_df, new_row], ignore_index=True)
        
        sale_id = self.next_sale_id
        self.next_sale_id += 1
        return sale_id
    
    def get_sales_by_date_range(self, start_date: date, end_date: date) -> pd.DataFrame:
        """Get sales within a date range."""
        return self.sales_df[
            (self.sales_df['sale_date'].dt.date >= start_date) &
            (self.sales_df['sale_date'].dt.date <= end_date)
        ]
    
    def get_sales_summary(self) -> Dict:
        """Get sales summary statistics."""
        if self.sales_df.empty:
            return {
                'total_sales': 0,
                'total_revenue': 0.0,
                'average_sale_price': 0.0,
                'total_commission': 0.0
            }
        
        return {
            'total_sales': len(self.sales_df),
            'total_revenue': self.sales_df['final_price'].sum(),
            'average_sale_price': self.sales_df['final_price'].mean(),
            'total_commission': self.sales_df['commission'].sum()
        }


class CustomerManager:
    """Class to manage customer information using pandas DataFrame."""
    
    def __init__(self):
        """Initialize empty customer records."""
        self.customers_df = pd.DataFrame(columns=[
            'customer_id', 'first_name', 'last_name', 'email', 'phone',
            'address', 'city', 'state', 'zip_code', 'date_registered',
            'preferred_contact', 'notes'
        ])
        self.next_customer_id = 1
    
    def add_customer(self, first_name: str, last_name: str, email: str,
                    phone: str, address: str = '', city: str = '',
                    state: str = '', zip_code: str = '',
                    preferred_contact: str = 'email', notes: str = '') -> int:
        """Add a new customer."""
        customer_data = {
            'customer_id': self.next_customer_id,
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'phone': phone,
            'address': address,
            'city': city,
            'state': state,
            'zip_code': zip_code,
            'date_registered': datetime.now(),
            'preferred_contact': preferred_contact,
            'notes': notes
        }
        
        new_row = pd.DataFrame([customer_data])
        self.customers_df = pd.concat([self.customers_df, new_row], ignore_index=True)
        
        customer_id = self.next_customer_id
        self.next_customer_id += 1
        return customer_id
    
    def search_customers(self, **kwargs) -> pd.DataFrame:
        """Search customers by various criteria."""
        result = self.customers_df.copy()
        
        for key, value in kwargs.items():
            if key in self.customers_df.columns and value is not None:
                if isinstance(value, str):
                    result = result[result[key].str.contains(value, case=False, na=False)]
                else:
                    result = result[result[key] == value]
        
        return result
    
    def get_customer_by_id(self, customer_id: int) -> Optional[pd.Series]:
        """Get specific customer by ID."""
        customer = self.customers_df[self.customers_df['customer_id'] == customer_id]
        return customer.iloc[0] if not customer.empty else None
    
    def update_customer(self, customer_id: int, **kwargs) -> bool:
        """Update customer information."""
        if customer_id in self.customers_df['customer_id'].values:
            for key, value in kwargs.items():
                if key in self.customers_df.columns:
                    self.customers_df.loc[self.customers_df['customer_id'] == customer_id, key] = value
            return True
        return False