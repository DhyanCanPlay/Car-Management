"""
Car Showroom Management System
A comprehensive car dealership management system using pandas, numpy, and matplotlib.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Union
import json
import os


class CarShowroomManagement:
    """Complete car showroom management system."""
    
    def __init__(self):
        """Initialize the car showroom management system."""
        # Initialize DataFrames
        self.cars_df = pd.DataFrame(columns=[
            'car_id', 'make', 'model', 'year', 'color', 'engine_type',
            'transmission', 'fuel_type', 'mileage', 'price', 'status',
            'date_added', 'vin', 'category'
        ])
        
        self.sales_df = pd.DataFrame(columns=[
            'sale_id', 'car_id', 'customer_id', 'sale_date', 'sale_price',
            'discount', 'final_price', 'payment_method', 'salesperson',
            'commission', 'notes'
        ])
        
        self.customers_df = pd.DataFrame(columns=[
            'customer_id', 'first_name', 'last_name', 'email', 'phone',
            'address', 'city', 'state', 'zip_code', 'date_registered',
            'preferred_contact', 'notes'
        ])
        
        # Initialize ID counters
        self.next_car_id = 1
        self.next_sale_id = 1
        self.next_customer_id = 1
        
        # Sales targets
        self.targets = {}
    
    # =================
    # CAR INVENTORY METHODS
    # =================
    
    def add_car(self, make: str, model: str, year: int, color: str, 
                engine_type: str, transmission: str, fuel_type: str,
                mileage: int, price: float, vin: str, category: str = 'sedan') -> int:
        """Add a new car to inventory with validation."""
        
        # Validate VIN
        if not self.validate_vin(vin):
            print(f"❌ Invalid VIN format: {vin}")
            print("   VIN must be exactly 17 characters (letters and numbers only)")
            return -1
        
        # Check for duplicate VIN
        if not self.cars_df.empty and vin in self.cars_df['vin'].values:
            print(f"❌ Car with VIN {vin} already exists in inventory")
            return -1
        
        # Validate year
        current_year = datetime.now().year
        if not (1900 <= year <= current_year + 2):
            print(f"❌ Invalid year: {year}. Must be between 1900 and {current_year + 2}")
            return -1
        
        # Validate price
        if price <= 0:
            print(f"❌ Invalid price: {price}. Must be greater than 0")
            return -1
        
        car_data = {
            'car_id': self.next_car_id,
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
        
        new_row = pd.DataFrame([car_data])
        if self.cars_df.empty:
            self.cars_df = new_row
        else:
            self.cars_df = pd.concat([self.cars_df, new_row], ignore_index=True)
        
        car_id = self.next_car_id
        self.next_car_id += 1
        print(f"✅ Added car: {make} {model} {year} (ID: {car_id})")
        return car_id
    
    def validate_vin(self, vin: str) -> bool:
        """Validate VIN format - must be exactly 17 alphanumeric characters."""
        import re
        # VIN should be exactly 17 characters, letters and numbers only
        # Remove any spaces or special characters for validation
        cleaned_vin = re.sub(r'[^A-Za-z0-9]', '', vin.upper())
        
        # Check length and character validity
        if len(cleaned_vin) == 17 and cleaned_vin.isalnum():
            # VINs don't contain I, O, or Q to avoid confusion with 1 and 0
            forbidden_chars = ['I', 'O', 'Q']
            return not any(char in cleaned_vin for char in forbidden_chars)
        
        return False
    
    def remove_car(self, car_id: int) -> bool:
        """Remove a car from inventory."""
        if car_id in self.cars_df['car_id'].values:
            car = self.cars_df[self.cars_df['car_id'] == car_id].iloc[0]
            self.cars_df = self.cars_df[self.cars_df['car_id'] != car_id]
            print(f"✅ Removed car: {car['make']} {car['model']} (ID: {car_id})")
            return True
        print(f"❌ Car with ID {car_id} not found")
        return False
    
    def update_car_status(self, car_id: int, status: str) -> bool:
        """Update car status (available, sold, reserved, maintenance)."""
        if car_id in self.cars_df['car_id'].values:
            self.cars_df.loc[self.cars_df['car_id'] == car_id, 'status'] = status
            car = self.cars_df[self.cars_df['car_id'] == car_id].iloc[0]
            print(f"✅ Updated {car['make']} {car['model']} status to: {status}")
            return True
        print(f"❌ Car with ID {car_id} not found")
        return False
    
    def modify_car(self, car_id: int, **kwargs) -> bool:
        """Modify car details (price, color, mileage, etc.)."""
        if car_id not in self.cars_df['car_id'].values:
            print(f"❌ Car with ID {car_id} not found")
            return False
        
        car_index = self.cars_df[self.cars_df['car_id'] == car_id].index[0]
        car = self.cars_df.loc[car_index].copy()
        
        modified_fields = []
        for field, new_value in kwargs.items():
            if field in self.cars_df.columns and field != 'car_id':
                old_value = car[field]
                self.cars_df.loc[car_index, field] = new_value
                modified_fields.append(f"{field}: {old_value} → {new_value}")
        
        if modified_fields:
            print(f"✅ Modified {car['make']} {car['model']} (ID: {car_id}):")
            for field in modified_fields:
                print(f"   • {field}")
            return True
        else:
            print(f"❌ No valid fields provided for modification")
            return False
    
    def get_car_details(self, car_id: int) -> Optional[pd.Series]:
        """Get detailed information about a specific car."""
        if car_id in self.cars_df['car_id'].values:
            return self.cars_df[self.cars_df['car_id'] == car_id].iloc[0]
        return None
    
    def get_cars_by_status(self, status: str) -> pd.DataFrame:
        """Get all cars with a specific status."""
        return self.cars_df[self.cars_df['status'] == status]
    
    def get_aging_inventory(self, days_threshold: int = 30) -> pd.DataFrame:
        """Get cars that have been in inventory longer than threshold days."""
        if self.cars_df.empty:
            return pd.DataFrame()
        
        cutoff_date = datetime.now() - timedelta(days=days_threshold)
        aging_cars = self.cars_df[
            (self.cars_df['date_added'] < cutoff_date) & 
            (self.cars_df['status'] == 'available')
        ].copy()
        
        if not aging_cars.empty:
            aging_cars['days_in_inventory'] = (datetime.now() - aging_cars['date_added']).dt.days
            aging_cars = aging_cars.sort_values('days_in_inventory', ascending=False)
        
        return aging_cars
    
    def bulk_status_update(self, car_ids: List[int], new_status: str) -> Dict:
        """Update status for multiple cars at once."""
        results = {'success': [], 'failed': []}
        
        for car_id in car_ids:
            if self.update_car_status(car_id, new_status):
                results['success'].append(car_id)
            else:
                results['failed'].append(car_id)
        
        print(f"✅ Bulk update completed: {len(results['success'])} successful, {len(results['failed'])} failed")
        return results
    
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
    
    # =================
    # CUSTOMER METHODS
    # =================
    
    def add_customer(self, first_name: str, last_name: str, email: str,
                    phone: str, address: str = '', city: str = '',
                    state: str = '', zip_code: str = '',
                    preferred_contact: str = 'email', notes: str = '') -> int:
        """Add a new customer with validation."""
        
        # Validate phone number
        if not self.validate_phone_number(phone):
            print(f"❌ Invalid phone number format: {phone}")
            print("   Phone should contain only numbers, spaces, dashes, parentheses, and plus sign")
            print("   Examples: 555-123-4567, (555) 123-4567, +1-555-123-4567")
            return -1
        
        # Validate email
        if not self.validate_email(email):
            print(f"❌ Invalid email format: {email}")
            return -1
        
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
        if self.customers_df.empty:
            self.customers_df = new_row
        else:
            self.customers_df = pd.concat([self.customers_df, new_row], ignore_index=True)
        
        customer_id = self.next_customer_id
        self.next_customer_id += 1
        print(f"✅ Added customer: {first_name} {last_name} (ID: {customer_id})")
        return customer_id
    
    def validate_phone_number(self, phone: str) -> bool:
        """Validate phone number format - only allow numbers and common formatting characters."""
        import re
        # Allow numbers, spaces, dashes, parentheses, plus sign, and dots
        # Remove any spaces first for easier validation
        cleaned_phone = phone.replace(" ", "")
        
        # Pattern allows: +1-555-123-4567, (555)123-4567, 555.123.4567, 5551234567, etc.
        pattern = r'^[\+]?[\d\-\(\)\.]{10,}$'
        
        if re.match(pattern, cleaned_phone):
            # Additional check: ensure there are at least 10 digits
            digits_only = re.sub(r'[^\d]', '', phone)
            return len(digits_only) >= 10
        
        return False
    
    def validate_email(self, email: str) -> bool:
        """Validate email format."""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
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
    
    # =================
    # SALES METHODS
    # =================
    
    def record_sale(self, car_id: int, customer_id: int, sale_price: float,
                   discount: float = 0.0, payment_method: str = 'cash',
                   salesperson: str = '', notes: str = '') -> int:
        """Record a new car sale."""
        # Check if car exists and is available
        if car_id not in self.cars_df['car_id'].values:
            print(f"❌ Car with ID {car_id} not found")
            return -1
        
        car = self.cars_df[self.cars_df['car_id'] == car_id].iloc[0]
        if car['status'] != 'available':
            print(f"❌ Car {car['make']} {car['model']} is not available (status: {car['status']})")
            return -1
        
        # Check if customer exists
        if customer_id not in self.customers_df['customer_id'].values:
            print(f"❌ Customer with ID {customer_id} not found")
            return -1
        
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
        if self.sales_df.empty:
            self.sales_df = new_row
        else:
            self.sales_df = pd.concat([self.sales_df, new_row], ignore_index=True)
        
        # Update car status to sold
        self.update_car_status(car_id, 'sold')
        
        sale_id = self.next_sale_id
        self.next_sale_id += 1
        
        customer = self.customers_df[self.customers_df['customer_id'] == customer_id].iloc[0]
        print(f"✅ Sale recorded: {car['make']} {car['model']} to {customer['first_name']} {customer['last_name']} for ${final_price:,.2f}")
        return sale_id
    
    def sell_car_interactive(self, car_id: int) -> bool:
        """Interactive car selling process with detailed transaction handling."""
        # Get car details
        car = self.get_car_details(car_id)
        if car is None:
            print(f"❌ Car with ID {car_id} not found")
            return False
        
        if car['status'] != 'available':
            print(f"❌ Car {car['make']} {car['model']} is not available (status: {car['status']})")
            return False
        
        print(f"\n🚗 Selling: {car['make']} {car['model']} {car['year']}")
        print(f"   Color: {car['color']}")
        print(f"   Mileage: {car['mileage']:,} miles")
        print(f"   Listed Price: ${car['price']:,.2f}")
        print(f"   VIN: {car['vin']}")
        
        # Customer selection
        print(f"\n👥 Available customers:")
        if self.customers_df.empty:
            print("❌ No customers in database. Please add a customer first.")
            return False
        
        for _, customer in self.customers_df.iterrows():
            print(f"   ID {customer['customer_id']}: {customer['first_name']} {customer['last_name']} - {customer['email']}")
        
        try:
            customer_id = int(input("\nEnter Customer ID: "))
            if customer_id not in self.customers_df['customer_id'].values:
                print(f"❌ Customer with ID {customer_id} not found")
                return False
            
            # Sale details
            sale_price = float(input(f"Sale Price (Listed: ${car['price']:,.2f}): ") or car['price'])
            discount = float(input("Discount amount (0 if none): ") or "0")
            
            print("\nPayment methods: cash, financing, lease, trade-in")
            payment_method = input("Payment method: ").strip() or "cash"
            
            salesperson = input("Salesperson name: ").strip()
            notes = input("Additional notes (optional): ").strip()
            
            # Confirm sale
            final_price = sale_price - discount
            print(f"\n📋 Sale Summary:")
            print(f"   Car: {car['make']} {car['model']} {car['year']}")
            print(f"   Customer: {self.customers_df[self.customers_df['customer_id'] == customer_id].iloc[0]['first_name']} {self.customers_df[self.customers_df['customer_id'] == customer_id].iloc[0]['last_name']}")
            print(f"   Sale Price: ${sale_price:,.2f}")
            print(f"   Discount: ${discount:,.2f}")
            print(f"   Final Price: ${final_price:,.2f}")
            print(f"   Payment Method: {payment_method}")
            
            confirm = input("\nConfirm sale? (y/n): ").strip().lower()
            if confirm == 'y':
                sale_id = self.record_sale(car_id, customer_id, sale_price, discount, payment_method, salesperson, notes)
                if sale_id > 0:
                    print(f"✅ Sale completed successfully! Sale ID: {sale_id}")
                    return True
            else:
                print("❌ Sale cancelled")
                return False
                
        except ValueError:
            print("❌ Invalid input. Please enter valid numbers.")
            return False
        except Exception as e:
            print(f"❌ Error during sale: {str(e)}")
            return False
        
        return False
    
    def get_sales_by_date_range(self, start_date: date, end_date: date) -> pd.DataFrame:
        """Get sales within a date range."""
        return self.sales_df[
            (self.sales_df['sale_date'].dt.date >= start_date) &
            (self.sales_df['sale_date'].dt.date <= end_date)
        ]
    
    # =================
    # INVENTORY MANAGEMENT METHODS
    # =================
    
    def get_inventory_alerts(self) -> Dict:
        """Get inventory alerts and recommendations."""
        alerts = {
            'aging_inventory': [],
            'low_stock_models': [],
            'overpriced_cars': [],
            'maintenance_due': []
        }
        
        # Aging inventory (over 90 days)
        aging_cars = self.get_aging_inventory(90)
        if not aging_cars.empty:
            alerts['aging_inventory'] = aging_cars[['car_id', 'make', 'model', 'days_in_inventory', 'price']].to_dict('records')
        
        # Low stock by model (less than 2 available)
        if not self.cars_df.empty:
            available_cars = self.cars_df[self.cars_df['status'] == 'available']
            model_counts = available_cars.groupby(['make', 'model']).size()
            low_stock = model_counts[model_counts < 2]
            alerts['low_stock_models'] = [{'make': make, 'model': model, 'count': count} 
                                        for (make, model), count in low_stock.items()]
        
        # Cars in maintenance for over 30 days
        maintenance_cars = self.cars_df[self.cars_df['status'] == 'maintenance'].copy()
        if not maintenance_cars.empty:
            maintenance_cars['days_in_maintenance'] = (datetime.now() - maintenance_cars['date_added']).dt.days
            overdue_maintenance = maintenance_cars[maintenance_cars['days_in_maintenance'] > 30]
            alerts['maintenance_due'] = overdue_maintenance[['car_id', 'make', 'model', 'days_in_maintenance']].to_dict('records')
        
        return alerts
    
    def get_inventory_valuation(self) -> Dict:
        """Get detailed inventory valuation by various categories."""
        if self.cars_df.empty:
            return {'message': 'No inventory data available'}
        
        valuation = {
            'total_inventory_value': self.cars_df['price'].sum(),
            'available_inventory_value': self.cars_df[self.cars_df['status'] == 'available']['price'].sum(),
            'by_status': {},
            'by_make': {},
            'by_category': {},
            'by_year_range': {}
        }
        
        # Valuation by status
        status_val = self.cars_df.groupby('status').agg({
            'car_id': 'count',
            'price': 'sum'
        }).round(2)
        valuation['by_status'] = status_val.to_dict()
        
        # Valuation by make
        make_val = self.cars_df.groupby('make').agg({
            'car_id': 'count',
            'price': ['sum', 'mean']
        }).round(2)
        valuation['by_make'] = make_val.to_dict()
        
        # Valuation by category
        category_val = self.cars_df.groupby('category').agg({
            'car_id': 'count',
            'price': ['sum', 'mean']
        }).round(2)
        valuation['by_category'] = category_val.to_dict()
        
        # Valuation by year ranges
        current_year = datetime.now().year
        self.cars_df['year_range'] = pd.cut(self.cars_df['year'], 
                                          bins=[1900, current_year-10, current_year-5, current_year-2, current_year+1],
                                          labels=['10+ years', '5-10 years', '2-5 years', 'Recent'])
        
        year_val = self.cars_df.groupby('year_range').agg({
            'car_id': 'count',
            'price': ['sum', 'mean']
        }).round(2)
        valuation['by_year_range'] = year_val.to_dict()
        
        return valuation
    
    def advanced_search(self, **criteria) -> pd.DataFrame:
        """Advanced search with multiple criteria and ranges."""
        result = self.cars_df.copy()
        
        # Text-based searches
        for field in ['make', 'model', 'color', 'engine_type', 'transmission', 'fuel_type', 'category', 'status']:
            if field in criteria and criteria[field]:
                result = result[result[field].str.contains(str(criteria[field]), case=False, na=False)]
        
        # Numeric range searches
        if 'year_min' in criteria and criteria['year_min']:
            result = result[result['year'] >= criteria['year_min']]
        if 'year_max' in criteria and criteria['year_max']:
            result = result[result['year'] <= criteria['year_max']]
        
        if 'price_min' in criteria and criteria['price_min']:
            result = result[result['price'] >= criteria['price_min']]
        if 'price_max' in criteria and criteria['price_max']:
            result = result[result['price'] <= criteria['price_max']]
        
        if 'mileage_min' in criteria and criteria['mileage_min']:
            result = result[result['mileage'] >= criteria['mileage_min']]
        if 'mileage_max' in criteria and criteria['mileage_max']:
            result = result[result['mileage'] <= criteria['mileage_max']]
        
        # Date range searches
        if 'added_after' in criteria and criteria['added_after']:
            result = result[result['date_added'] >= pd.to_datetime(criteria['added_after'])]
        if 'added_before' in criteria and criteria['added_before']:
            result = result[result['date_added'] <= pd.to_datetime(criteria['added_before'])]
        
        return result
    
    def generate_inventory_report(self) -> str:
        """Generate a comprehensive inventory report."""
        report = []
        report.append("📋 COMPREHENSIVE INVENTORY REPORT")
        report.append("=" * 50)
        report.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Summary statistics
        summary = self.get_inventory_summary()
        report.append(f"\n📊 INVENTORY SUMMARY:")
        report.append(f"   Total Cars: {summary['total_cars']}")
        report.append(f"   Available: {summary['available_cars']}")
        report.append(f"   Sold: {summary['sold_cars']}")
        report.append(f"   Reserved: {summary['reserved_cars']}")
        report.append(f"   In Maintenance: {summary['maintenance_cars']}")
        report.append(f"   Total Value: ${summary['total_value']:,.2f}")
        report.append(f"   Average Price: ${summary['average_price']:,.2f}")
        
        # Alerts
        alerts = self.get_inventory_alerts()
        report.append(f"\n⚠️ INVENTORY ALERTS:")
        
        if alerts['aging_inventory']:
            report.append(f"   🕒 Aging Inventory ({len(alerts['aging_inventory'])} cars over 90 days):")
            for car in alerts['aging_inventory'][:5]:  # Show top 5
                report.append(f"      • {car['make']} {car['model']} - {car['days_in_inventory']} days")
        
        if alerts['low_stock_models']:
            report.append(f"   📉 Low Stock Models:")
            for model in alerts['low_stock_models']:
                report.append(f"      • {model['make']} {model['model']} - {model['count']} available")
        
        if alerts['maintenance_due']:
            report.append(f"   🔧 Maintenance Overdue:")
            for car in alerts['maintenance_due']:
                report.append(f"      • {car['make']} {car['model']} - {car['days_in_maintenance']} days")
        
        # Top performers
        if not self.cars_df.empty:
            report.append(f"\n🏆 TOP PERFORMING MAKES:")
            make_counts = self.cars_df['make'].value_counts().head(5)
            for make, count in make_counts.items():
                report.append(f"   • {make}: {count} cars")
        
        return "\n".join(report)
    
    def export_inventory_to_csv(self, filename: str = None) -> str:
        """Export current inventory to CSV file."""
        if filename is None:
            filename = f"inventory_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        self.cars_df.to_csv(filename, index=False)
        print(f"✅ Inventory exported to {filename}")
        return filename
    
    def import_cars_from_csv(self, filename: str) -> bool:
        """Import cars from CSV file."""
        try:
            import_df = pd.read_csv(filename)
            
            # Validate required columns
            required_cols = ['make', 'model', 'year', 'color', 'price', 'vin']
            missing_cols = [col for col in required_cols if col not in import_df.columns]
            
            if missing_cols:
                print(f"❌ Missing required columns: {missing_cols}")
                return False
            
            imported_count = 0
            for _, row in import_df.iterrows():
                try:
                    self.add_car(
                        make=row['make'],
                        model=row['model'],
                        year=int(row['year']),
                        color=row['color'],
                        engine_type=row.get('engine_type', '2.0L I4'),
                        transmission=row.get('transmission', 'Automatic'),
                        fuel_type=row.get('fuel_type', 'Gasoline'),
                        mileage=int(row.get('mileage', 0)),
                        price=float(row['price']),
                        vin=row['vin'],
                        category=row.get('category', 'sedan')
                    )
                    imported_count += 1
                except Exception as e:
                    print(f"❌ Error importing row: {e}")
                    continue
            
            print(f"✅ Successfully imported {imported_count} cars from {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Error importing from CSV: {str(e)}")
            return False
    
    def get_inventory_summary(self) -> Dict:
        """Get comprehensive inventory summary."""
        if self.cars_df.empty:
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
        
        status_counts = self.cars_df['status'].value_counts()
        
        return {
            'total_cars': len(self.cars_df),
            'available_cars': status_counts.get('available', 0),
            'sold_cars': status_counts.get('sold', 0),
            'reserved_cars': status_counts.get('reserved', 0),
            'maintenance_cars': status_counts.get('maintenance', 0),
            'total_value': self.cars_df['price'].sum(),
            'average_price': self.cars_df['price'].mean(),
            'newest_year': self.cars_df['year'].max() if not self.cars_df.empty else 0,
            'oldest_year': self.cars_df['year'].min() if not self.cars_df.empty else 0
        }
    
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
            'total_commission': self.sales_df['commission'].sum(),
            'total_discounts': self.sales_df['discount'].sum()
        }
    
    # =================
    # VISUALIZATION METHODS
    # =================
    
    def plot_inventory_by_make(self, save_path: str = None):
        """Plot inventory distribution by car make."""
        if self.cars_df.empty:
            print("❌ No inventory data to plot")
            return
        
        make_counts = self.cars_df['make'].value_counts()
        
        plt.figure(figsize=(12, 6))
        bars = plt.bar(make_counts.index, make_counts.values, color='skyblue', edgecolor='navy')
        plt.title('Inventory Distribution by Car Make', fontsize=16, fontweight='bold')
        plt.xlabel('Car Make', fontsize=12)
        plt.ylabel('Number of Cars', fontsize=12)
        plt.xticks(rotation=45)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{int(height)}', ha='center', va='bottom')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Chart saved to {save_path}")
        
        plt.show()
    
    def plot_sales_trend(self, days: int = 30, save_path: str = None):
        """Plot sales trend over time."""
        if self.sales_df.empty:
            print("❌ No sales data to plot")
            return
        
        # Get sales from last 'days' days
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        recent_sales = self.sales_df[self.sales_df['sale_date'] >= start_date].copy()
        
        if recent_sales.empty:
            print(f"❌ No sales data in the last {days} days")
            return
        
        # Group by date
        recent_sales['date'] = recent_sales['sale_date'].dt.date
        daily_sales = recent_sales.groupby('date').agg({
            'sale_id': 'count',
            'final_price': 'sum'
        }).reset_index()
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Sales count trend
        ax1.plot(daily_sales['date'], daily_sales['sale_id'], marker='o', linewidth=2, markersize=6)
        ax1.set_title(f'Daily Sales Count - Last {days} Days', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Number of Sales', fontsize=12)
        ax1.grid(True, alpha=0.3)
        
        # Revenue trend
        ax2.plot(daily_sales['date'], daily_sales['final_price'], marker='s', color='green', linewidth=2, markersize=6)
        ax2.set_title(f'Daily Revenue - Last {days} Days', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Date', fontsize=12)
        ax2.set_ylabel('Revenue ($)', fontsize=12)
        ax2.grid(True, alpha=0.3)
        
        # Format y-axis for revenue
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Chart saved to {save_path}")
        
        plt.show()
    
    def plot_price_distribution(self, save_path: str = None):
        """Plot price distribution of cars in inventory."""
        if self.cars_df.empty:
            print("❌ No inventory data to plot")
            return
        
        plt.figure(figsize=(12, 6))
        
        # Create histogram
        plt.hist(self.cars_df['price'], bins=20, color='lightblue', edgecolor='black', alpha=0.7)
        plt.title('Car Price Distribution', fontsize=16, fontweight='bold')
        plt.xlabel('Price ($)', fontsize=12)
        plt.ylabel('Number of Cars', fontsize=12)
        
        # Add statistics
        mean_price = self.cars_df['price'].mean()
        median_price = self.cars_df['price'].median()
        
        plt.axvline(mean_price, color='red', linestyle='--', linewidth=2, label=f'Mean: ${mean_price:,.0f}')
        plt.axvline(median_price, color='orange', linestyle='--', linewidth=2, label=f'Median: ${median_price:,.0f}')
        
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Format x-axis
        plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Chart saved to {save_path}")
        
        plt.show()
    
    def plot_sales_by_category(self, save_path: str = None):
        """Plot sales distribution by car category."""
        if self.sales_df.empty or self.cars_df.empty:
            print("❌ No sales or inventory data to plot")
            return
        
        # Join sales with car data to get categories
        sales_with_cars = self.sales_df.merge(
            self.cars_df[['car_id', 'category']], on='car_id', how='left'
        )
        
        category_sales = sales_with_cars.groupby('category').agg({
            'sale_id': 'count',
            'final_price': 'sum'
        })
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Sales count by category
        ax1.pie(category_sales['sale_id'], labels=category_sales.index, autopct='%1.1f%%', startangle=90)
        ax1.set_title('Sales Count by Category', fontsize=14, fontweight='bold')
        
        # Revenue by category
        ax2.pie(category_sales['final_price'], labels=category_sales.index, autopct='%1.1f%%', startangle=90)
        ax2.set_title('Revenue by Category', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Chart saved to {save_path}")
        
        plt.show()
    
    def create_dashboard(self, save_path: str = None):
        """Create a comprehensive dashboard with multiple charts."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. Inventory by Make (Top 10)
        if not self.cars_df.empty:
            make_counts = self.cars_df['make'].value_counts().head(10)
            ax1.bar(make_counts.index, make_counts.values, color='skyblue')
            ax1.set_title('Top 10 Makes in Inventory', fontweight='bold')
            ax1.set_ylabel('Count')
            ax1.tick_params(axis='x', rotation=45)
        
        # 2. Sales vs Inventory Status
        if not self.cars_df.empty:
            status_counts = self.cars_df['status'].value_counts()
            ax2.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%')
            ax2.set_title('Car Status Distribution', fontweight='bold')
        
        # 3. Monthly Sales Trend
        if not self.sales_df.empty:
            sales_copy = self.sales_df.copy()
            sales_copy['month'] = sales_copy['sale_date'].dt.to_period('M')
            monthly_sales = sales_copy.groupby('month')['final_price'].sum()
            ax3.plot(range(len(monthly_sales)), monthly_sales.values, marker='o')
            ax3.set_title('Monthly Revenue Trend', fontweight='bold')
            ax3.set_ylabel('Revenue ($)')
            ax3.set_xlabel('Month')
        
        # 4. Price Range Distribution
        if not self.cars_df.empty:
            # Create price ranges
            self.cars_df['price_range'] = pd.cut(self.cars_df['price'], 
                                               bins=[0, 20000, 40000, 60000, 80000, float('inf')],
                                               labels=['<$20K', '$20K-40K', '$40K-60K', '$60K-80K', '>$80K'])
            range_counts = self.cars_df['price_range'].value_counts()
            ax4.bar(range_counts.index, range_counts.values, color='lightgreen')
            ax4.set_title('Cars by Price Range', fontweight='bold')
            ax4.set_ylabel('Count')
            ax4.tick_params(axis='x', rotation=45)
        
        plt.suptitle('Car Showroom Dashboard', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Dashboard saved to {save_path}")
        
        plt.show()
    
    # =================
    # DATA MANAGEMENT METHODS
    # =================
    
    def save_data_csv(self, base_filename: str = 'showroom_data'):
        """Save all data to separate CSV files."""
        try:
            # Save each DataFrame to a separate CSV file
            cars_file = f"{base_filename}_cars.csv"
            sales_file = f"{base_filename}_sales.csv"
            customers_file = f"{base_filename}_customers.csv"
            
            self.cars_df.to_csv(cars_file, index=False)
            self.sales_df.to_csv(sales_file, index=False)
            self.customers_df.to_csv(customers_file, index=False)
            
            # Save metadata (ID counters) to a simple text file
            metadata_file = f"{base_filename}_metadata.txt"
            with open(metadata_file, 'w') as f:
                f.write(f"next_car_id={self.next_car_id}\n")
                f.write(f"next_sale_id={self.next_sale_id}\n")
                f.write(f"next_customer_id={self.next_customer_id}\n")
            
            print(f"✅ Data saved to CSV files:")
            print(f"   • {cars_file}")
            print(f"   • {sales_file}")
            print(f"   • {customers_file}")
            print(f"   • {metadata_file}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving to CSV: {str(e)}")
            return False
    
    def load_data_csv(self, base_filename: str = 'showroom_data'):
        """Load data from CSV files."""
        try:
            cars_file = f"{base_filename}_cars.csv"
            sales_file = f"{base_filename}_sales.csv"
            customers_file = f"{base_filename}_customers.csv"
            metadata_file = f"{base_filename}_metadata.txt"
            
            # Load DataFrames
            if os.path.exists(cars_file):
                self.cars_df = pd.read_csv(cars_file)
                # Convert date columns
                if not self.cars_df.empty and 'date_added' in self.cars_df.columns:
                    self.cars_df['date_added'] = pd.to_datetime(self.cars_df['date_added'])
            
            if os.path.exists(sales_file):
                self.sales_df = pd.read_csv(sales_file)
                # Convert date columns
                if not self.sales_df.empty and 'sale_date' in self.sales_df.columns:
                    self.sales_df['sale_date'] = pd.to_datetime(self.sales_df['sale_date'])
            
            if os.path.exists(customers_file):
                self.customers_df = pd.read_csv(customers_file)
                # Convert date columns
                if not self.customers_df.empty and 'date_registered' in self.customers_df.columns:
                    self.customers_df['date_registered'] = pd.to_datetime(self.customers_df['date_registered'])
            
            # Load metadata
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r') as f:
                    for line in f:
                        if '=' in line:
                            key, value = line.strip().split('=')
                            if key == 'next_car_id':
                                self.next_car_id = int(value)
                            elif key == 'next_sale_id':
                                self.next_sale_id = int(value)
                            elif key == 'next_customer_id':
                                self.next_customer_id = int(value)
            
            print(f"✅ Data loaded from CSV files")
            return True
            
        except Exception as e:
            print(f"❌ Error loading from CSV: {str(e)}")
            return False
        """Save all data to JSON file."""
        data = {
            'cars': self.cars_df.to_dict('records'),
            'sales': self.sales_df.to_dict('records'),
            'customers': self.customers_df.to_dict('records'),
            'next_ids': {
                'car_id': self.next_car_id,
                'sale_id': self.next_sale_id,
                'customer_id': self.next_customer_id
            },
            'targets': self.targets
        }
        
        # Convert datetime objects to strings
        for car in data['cars']:
            if isinstance(car.get('date_added'), datetime):
                car['date_added'] = car['date_added'].isoformat()
        
        for sale in data['sales']:
            if isinstance(sale.get('sale_date'), datetime):
                sale['sale_date'] = sale['sale_date'].isoformat()
        
        for customer in data['customers']:
            if isinstance(customer.get('date_registered'), datetime):
                customer['date_registered'] = customer['date_registered'].isoformat()
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"✅ Data saved to {filename}")
    
    def load_data(self, filename: str = 'showroom_data.json'):
        """Load data from JSON file."""
        if not os.path.exists(filename):
            print(f"❌ File {filename} not found")
            return False
        
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            # Load DataFrames
            self.cars_df = pd.DataFrame(data.get('cars', []))
            self.sales_df = pd.DataFrame(data.get('sales', []))
            self.customers_df = pd.DataFrame(data.get('customers', []))
            
            # Convert date strings back to datetime
            if not self.cars_df.empty:
                self.cars_df['date_added'] = pd.to_datetime(self.cars_df['date_added'])
            
            if not self.sales_df.empty:
                self.sales_df['sale_date'] = pd.to_datetime(self.sales_df['sale_date'])
            
            if not self.customers_df.empty:
                self.customers_df['date_registered'] = pd.to_datetime(self.customers_df['date_registered'])
            
            # Load ID counters
            next_ids = data.get('next_ids', {})
            self.next_car_id = next_ids.get('car_id', 1)
            self.next_sale_id = next_ids.get('sale_id', 1)
            self.next_customer_id = next_ids.get('customer_id', 1)
            
            # Load targets
            self.targets = data.get('targets', {})
            
            print(f"✅ Data loaded from {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Error loading data: {str(e)}")
            return False
    
    def generate_sample_data(self):
        """Generate sample data for testing."""
        print("🔄 Generating sample data...")
        
        # Sample customers
        customers = [
            ("John", "Smith", "john.smith@email.com", "555-0101", "123 Main St", "New York", "NY"),
            ("Sarah", "Johnson", "sarah.j@email.com", "555-0102", "456 Oak Ave", "Los Angeles", "CA"),
            ("Mike", "Williams", "mike.w@email.com", "555-0103", "789 Pine St", "Chicago", "IL"),
            ("Emily", "Brown", "emily.b@email.com", "555-0104", "321 Elm St", "Houston", "TX"),
            ("David", "Davis", "david.d@email.com", "555-0105", "654 Maple Ave", "Phoenix", "AZ")
        ]
        
        for first, last, email, phone, address, city, state in customers:
            self.add_customer(first, last, email, phone, address, city, state)
        
        # Sample cars
        cars = [
            ("Toyota", "Camry", 2022, "Silver", "2.5L I4", "Automatic", "Gasoline", 15000, 28500, "1HGBH41JXMN109186", "sedan"),
            ("Honda", "Accord", 2023, "Black", "1.5L Turbo", "CVT", "Gasoline", 8000, 32000, "1HGCV1F30JA000001", "sedan"),
            ("Ford", "F-150", 2022, "Blue", "3.5L V6", "Automatic", "Gasoline", 25000, 45000, "1FTEW1EP5JFC00001", "truck"),
            ("BMW", "X5", 2023, "White", "3.0L I6", "Automatic", "Gasoline", 12000, 65000, "5UXCR6C0XJ0000001", "suv"),
            ("Mercedes", "C-Class", 2022, "Red", "2.0L Turbo", "Automatic", "Gasoline", 18000, 55000, "55SWF4JB1JU000001", "sedan"),
            ("Audi", "Q7", 2023, "Gray", "3.0L V6", "Automatic", "Gasoline", 9000, 70000, "WA1VAAF70JD000001", "suv"),
            ("Tesla", "Model 3", 2022, "Blue", "Electric", "Automatic", "Electric", 22000, 48000, "5YJ3E1EA0JF000001", "sedan"),
            ("Chevrolet", "Silverado", 2022, "Black", "5.3L V8", "Automatic", "Gasoline", 30000, 42000, "1GCUYDED0JZ000001", "truck"),
            ("Nissan", "Altima", 2023, "White", "2.5L I4", "CVT", "Gasoline", 5000, 26000, "1N4BL4BV0JC000001", "sedan"),
            ("Hyundai", "Tucson", 2022, "Green", "2.5L I4", "Automatic", "Gasoline", 16000, 33000, "KMHL14JA0JA000001", "suv")
        ]
        
        for make, model, year, color, engine, trans, fuel, mileage, price, vin, category in cars:
            self.add_car(make, model, year, color, engine, trans, fuel, mileage, price, vin, category)
        
        # Sample sales
        sales_data = [
            (1, 1, 28000, 500, "financing", "Alice Johnson"),
            (2, 2, 32000, 1000, "cash", "Bob Smith"),
            (3, 3, 45000, 2000, "financing", "Alice Johnson"),
            (4, 4, 65000, 3000, "cash", "Charlie Brown"),
            (5, 5, 55000, 2500, "financing", "Alice Johnson")
        ]
        
        for car_id, customer_id, price, discount, payment, salesperson in sales_data:
            self.record_sale(car_id, customer_id, price, discount, payment, salesperson)
        
        print("✅ Sample data generated successfully!")
        
        # Print summary
        print(f"\n📊 Generated Data Summary:")
        print(f"   • {len(self.customers_df)} customers")
        print(f"   • {len(self.cars_df)} cars")
        print(f"   • {len(self.sales_df)} sales")
    
    def print_summary(self):
        """Print a comprehensive summary of the showroom."""
        print("\n" + "="*60)
        print("🚗 CAR SHOWROOM MANAGEMENT SYSTEM SUMMARY")
        print("="*60)
        
        # Inventory Summary
        inv_summary = self.get_inventory_summary()
        print(f"\n📦 INVENTORY SUMMARY:")
        print(f"   • Total Cars: {inv_summary['total_cars']}")
        print(f"   • Available: {inv_summary['available_cars']}")
        print(f"   • Sold: {inv_summary['sold_cars']}")
        print(f"   • Reserved: {inv_summary['reserved_cars']}")
        print(f"   • In Maintenance: {inv_summary['maintenance_cars']}")
        print(f"   • Total Value: ${inv_summary['total_value']:,.2f}")
        print(f"   • Average Price: ${inv_summary['average_price']:,.2f}")
        
        # Sales Summary
        sales_summary = self.get_sales_summary()
        print(f"\n💰 SALES SUMMARY:")
        print(f"   • Total Sales: {sales_summary['total_sales']}")
        print(f"   • Total Revenue: ${sales_summary['total_revenue']:,.2f}")
        print(f"   • Average Sale Price: ${sales_summary['average_sale_price']:,.2f}")
        print(f"   • Total Commission: ${sales_summary['total_commission']:,.2f}")
        print(f"   • Total Discounts: ${sales_summary['total_discounts']:,.2f}")
        
        # Customer Summary
        print(f"\n👥 CUSTOMER SUMMARY:")
        print(f"   • Total Customers: {len(self.customers_df)}")
        
        print("\n" + "="*60)


def main():
    """Main function to demonstrate the car showroom management system."""
    print("🚗 Welcome to the Car Showroom Management System!")
    print("="*60)
    
    # Create showroom instance
    showroom = CarShowroomManagement()
    
    # Try to load existing data
    if os.path.exists("showroom_data.csv"):
        print("� Loading existing data...")
        try:
            showroom.load_data_csv("showroom_data.csv")
        except:
            print("⚠️ Could not load existing data, starting fresh.")
    
    print("\n🎯 Car Showroom Management System Ready!")
    
    # Interactive menu
    def show_menu():
        print("\n🎯 Interactive Menu:")
        print("1. Add new car")
        print("2. Add new customer")
        print("3. Record sale")
        print("4. Search cars")
        print("5. View inventory summary")
        print("6. Generate charts")
        print("7. Sell car (Interactive)")
        print("8. Modify car details")
        print("9. Inventory management")
        print("10. Advanced search")
        print("11. Export/Import data")
        print("12. Generate sample data")
        print("13. Exit")
    
    show_menu()
    
    while True:
        try:
            choice = input("\nEnter your choice (1-13): ").strip()
            
            if choice == '1':
                print("\n➕ Add New Car:")
                make = input("Make: ")
                model = input("Model: ")
                
                # Year validation
                while True:
                    try:
                        year = int(input("Year: "))
                        current_year = datetime.now().year
                        if 1900 <= year <= current_year + 2:  # Allow up to 2 years in future
                            break
                        else:
                            print(f"❌ Year must be between 1900 and {current_year + 2}")
                    except ValueError:
                        print("❌ Please enter a valid year (numbers only)")
                
                color = input("Color: ")
                
                # Price validation
                while True:
                    try:
                        price = float(input("Price: "))
                        if price > 0:
                            break
                        else:
                            print("❌ Price must be greater than 0")
                    except ValueError:
                        print("❌ Please enter a valid price (numbers only)")
                
                # VIN validation
                while True:
                    vin = input("VIN: ")
                    if showroom.validate_vin(vin):
                        break
                    else:
                        print("❌ VIN must be 17 characters long and contain only letters and numbers")
                
                result = showroom.add_car(make, model, year, color, "2.5L I4", "Automatic", "Gasoline", 0, price, vin)
                if result == -1:
                    print("❌ Failed to add car due to validation errors")
                show_menu()
                
            elif choice == '2':
                print("\n➕ Add New Customer:")
                first_name = input("First Name: ")
                last_name = input("Last Name: ")
                
                # Email validation loop
                while True:
                    email = input("Email: ")
                    if showroom.validate_email(email):
                        break
                    else:
                        print("❌ Invalid email format. Please enter a valid email (e.g., john@example.com)")
                
                # Phone validation loop
                while True:
                    phone = input("Phone: ")
                    if showroom.validate_phone_number(phone):
                        break
                    else:
                        print("❌ Invalid phone number. Please use only numbers and formatting characters")
                        print("   Examples: 555-123-4567, (555) 123-4567, +1-555-123-4567")
                
                result = showroom.add_customer(first_name, last_name, email, phone)
                if result == -1:
                    print("❌ Failed to add customer due to validation errors")
                show_menu()
                
            elif choice == '3':
                print("\n💰 Record Sale:")
                available_cars = showroom.get_available_cars()
                if available_cars.empty:
                    print("❌ No available cars to sell")
                    show_menu()
                    continue
                    
                print("Available cars:")
                for _, car in available_cars.head().iterrows():
                    print(f"   ID {car['car_id']}: {car['make']} {car['model']} {car['year']} - ${car['price']:,.2f}")
                
                car_id = int(input("Car ID: "))
                customer_id = int(input("Customer ID: "))
                sale_price = float(input("Sale Price: "))
                discount = float(input("Discount (0 if none): ") or "0")
                showroom.record_sale(car_id, customer_id, sale_price, discount)
                show_menu()
                
            elif choice == '4':
                print("\n🔍 Search Cars:")
                make = input("Make (or press Enter to skip): ").strip()
                status = input("Status (available/sold/reserved) or press Enter to skip: ").strip()
                
                search_params = {}
                if make:
                    search_params['make'] = make
                if status:
                    search_params['status'] = status
                
                results = showroom.search_cars(**search_params)
                if results.empty:
                    print("❌ No cars found matching criteria")
                else:
                    print(f"\n✅ Found {len(results)} cars:")
                    for _, car in results.iterrows():
                        print(f"   {car['make']} {car['model']} {car['year']} - {car['status']} - ${car['price']:,.2f}")
                show_menu()
                
            elif choice == '5':
                showroom.print_summary()
                show_menu()
                
            elif choice == '6':
                print("\n📊 Generating fresh charts...")
                showroom.create_dashboard()
                show_menu()
                
            elif choice == '7':
                print("\n🚗 Interactive Car Sale:")
                available_cars = showroom.get_available_cars()
                if available_cars.empty:
                    print("❌ No available cars to sell")
                    show_menu()
                    continue
                
                print("Available cars:")
                for _, car in available_cars.iterrows():
                    print(f"   ID {car['car_id']}: {car['make']} {car['model']} {car['year']} - ${car['price']:,.2f}")
                
                car_id = int(input("Enter Car ID to sell: "))
                showroom.sell_car_interactive(car_id)
                show_menu()
                
            elif choice == '8':
                print("\n✏️ Modify Car Details:")
                if showroom.cars_df.empty:
                    print("❌ No cars in inventory")
                    show_menu()
                    continue
                
                print("Cars in inventory:")
                for _, car in showroom.cars_df.iterrows():
                    print(f"   ID {car['car_id']}: {car['make']} {car['model']} {car['year']} - {car['status']} - ${car['price']:,.2f}")
                
                car_id = int(input("Enter Car ID to modify: "))
                
                print("\nWhat would you like to modify?")
                print("1. Price")
                print("2. Color")
                print("3. Mileage")
                print("4. Status")
                print("5. Multiple fields")
                
                mod_choice = input("Choose option (1-5): ").strip()
                
                if mod_choice == '1':
                    new_price = float(input("New price: "))
                    showroom.modify_car(car_id, price=new_price)
                elif mod_choice == '2':
                    new_color = input("New color: ")
                    showroom.modify_car(car_id, color=new_color)
                elif mod_choice == '3':
                    new_mileage = int(input("New mileage: "))
                    showroom.modify_car(car_id, mileage=new_mileage)
                elif mod_choice == '4':
                    print("Status options: available, sold, reserved, maintenance")
                    new_status = input("New status: ")
                    showroom.modify_car(car_id, status=new_status)
                elif mod_choice == '5':
                    modifications = {}
                    if input("Update price? (y/n): ").lower() == 'y':
                        modifications['price'] = float(input("New price: "))
                    if input("Update color? (y/n): ").lower() == 'y':
                        modifications['color'] = input("New color: ")
                    if input("Update mileage? (y/n): ").lower() == 'y':
                        modifications['mileage'] = int(input("New mileage: "))
                    if input("Update status? (y/n): ").lower() == 'y':
                        print("Status options: available, sold, reserved, maintenance")
                        modifications['status'] = input("New status: ")
                    
                    if modifications:
                        showroom.modify_car(car_id, **modifications)
                    else:
                        print("❌ No modifications specified")
                
                show_menu()
                
            elif choice == '9':
                print("\n📦 Inventory Management:")
                print("1. View inventory alerts")
                print("2. View aging inventory")
                print("3. Inventory valuation report")
                print("4. Generate full inventory report")
                print("5. Bulk status update")
                
                inv_choice = input("Choose option (1-5): ").strip()
                
                if inv_choice == '1':
                    alerts = showroom.get_inventory_alerts()
                    print("\n⚠️ INVENTORY ALERTS:")
                    
                    if alerts['aging_inventory']:
                        print(f"\n🕒 Aging Inventory ({len(alerts['aging_inventory'])} cars):")
                        for car in alerts['aging_inventory']:
                            print(f"   • ID {car['car_id']}: {car['make']} {car['model']} - {car['days_in_inventory']} days")
                    
                    if alerts['low_stock_models']:
                        print(f"\n📉 Low Stock Models:")
                        for model in alerts['low_stock_models']:
                            print(f"   • {model['make']} {model['model']} - {model['count']} available")
                    
                    if alerts['maintenance_due']:
                        print(f"\n🔧 Maintenance Overdue:")
                        for car in alerts['maintenance_due']:
                            print(f"   • ID {car['car_id']}: {car['make']} {car['model']} - {car['days_in_maintenance']} days")
                    
                    if not any(alerts.values()):
                        print("✅ No alerts - inventory looks good!")
                
                elif inv_choice == '2':
                    days = int(input("Show cars older than how many days? (default 30): ") or "30")
                    aging = showroom.get_aging_inventory(days)
                    
                    if aging.empty:
                        print(f"✅ No cars in inventory older than {days} days")
                    else:
                        print(f"\n🕒 Cars in inventory longer than {days} days:")
                        for _, car in aging.iterrows():
                            print(f"   • ID {car['car_id']}: {car['make']} {car['model']} - {car['days_in_inventory']} days - ${car['price']:,.2f}")
                
                elif inv_choice == '3':
                    valuation = showroom.get_inventory_valuation()
                    print("\n💰 INVENTORY VALUATION:")
                    print(f"   Total Inventory Value: ${valuation['total_inventory_value']:,.2f}")
                    print(f"   Available Inventory Value: ${valuation['available_inventory_value']:,.2f}")
                    
                    print(f"\n📊 By Status:")
                    for status, data in valuation['by_status'].items():
                        print(f"   • {status}: {data['car_id']} cars, ${data['price']:,.2f}")
                
                elif inv_choice == '4':
                    report = showroom.generate_inventory_report()
                    print(report)
                    
                    save_report = input("\nSave report to file? (y/n): ").lower()
                    if save_report == 'y':
                        filename = f"inventory_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                        with open(filename, 'w') as f:
                            f.write(report)
                        print(f"✅ Report saved to {filename}")
                
                elif inv_choice == '5':
                    print("\nBulk Status Update:")
                    car_ids_input = input("Enter car IDs separated by commas: ")
                    car_ids = [int(x.strip()) for x in car_ids_input.split(',') if x.strip().isdigit()]
                    
                    print("Status options: available, sold, reserved, maintenance")
                    new_status = input("New status for all selected cars: ")
                    
                    if car_ids and new_status:
                        showroom.bulk_status_update(car_ids, new_status)
                    else:
                        print("❌ Invalid input")
                
                show_menu()
                
            elif choice == '10':
                print("\n🔍 Advanced Search:")
                criteria = {}
                
                # Text fields
                if make := input("Make (optional): ").strip():
                    criteria['make'] = make
                if model := input("Model (optional): ").strip():
                    criteria['model'] = model
                if color := input("Color (optional): ").strip():
                    criteria['color'] = color
                if status := input("Status (optional): ").strip():
                    criteria['status'] = status
                
                # Numeric ranges
                if year_min := input("Minimum year (optional): ").strip():
                    criteria['year_min'] = int(year_min)
                if year_max := input("Maximum year (optional): ").strip():
                    criteria['year_max'] = int(year_max)
                
                if price_min := input("Minimum price (optional): ").strip():
                    criteria['price_min'] = float(price_min)
                if price_max := input("Maximum price (optional): ").strip():
                    criteria['price_max'] = float(price_max)
                
                if mileage_max := input("Maximum mileage (optional): ").strip():
                    criteria['mileage_max'] = int(mileage_max)
                
                results = showroom.advanced_search(**criteria)
                
                if results.empty:
                    print("❌ No cars found matching criteria")
                else:
                    print(f"\n✅ Found {len(results)} cars:")
                    for _, car in results.iterrows():
                        print(f"   ID {car['car_id']}: {car['make']} {car['model']} {car['year']} - {car['color']} - {car['status']} - ${car['price']:,.2f}")
                
                show_menu()
                
            elif choice == '11':
                print("\n📁 Export/Import Data:")
                print("1. Export inventory to CSV")
                print("2. Import cars from CSV")
                print("3. Save all data to CSV files")
                print("4. Load all data from CSV files")
                print("5. Save all data to JSON")
                print("6. Load all data from JSON")
                
                data_choice = input("Choose option (1-6): ").strip()
                
                if data_choice == '1':
                    filename = input("Export filename (press Enter for auto-generated): ").strip()
                    showroom.export_inventory_to_csv(filename or None)
                
                elif data_choice == '2':
                    filename = input("Import filename: ").strip()
                    if filename:
                        showroom.import_cars_from_csv(filename)
                    else:
                        print("❌ Filename required")
                
                elif data_choice == '3':
                    filename = input("Base filename (default: showroom_data): ").strip()
                    showroom.save_data_csv(filename or "showroom_data")
                
                elif data_choice == '4':
                    filename = input("Base filename (default: showroom_data): ").strip()
                    showroom.load_data_csv(filename or "showroom_data")
                
                elif data_choice == '5':
                    filename = input("Save filename (default: showroom_data.json): ").strip()
                    showroom.save_data(filename or "showroom_data.json")
                
                elif data_choice == '6':
                    filename = input("Load filename (default: showroom_data.json): ").strip()
                    showroom.load_data(filename or "showroom_data.json")
                
                show_menu()
                
            elif choice == '12':
                print("\n� Generate Sample Data:")
                confirm = input("This will add sample cars, customers, and sales. Continue? (y/n): ").lower()
                if confirm == 'y':
                    showroom.generate_sample_data()
                    print("\n📊 Sample data generated! You can now:")
                    print("   • View inventory summary (option 5)")
                    print("   • Generate charts (option 6)")
                    print("   • Practice with the system")
                else:
                    print("❌ Sample data generation cancelled")
                show_menu()
                
            elif choice == '13':
                print("\n💾 Saving data before exit...")
                showroom.save_data_csv("showroom_data")
                print("\n�👋 Thank you for using the Car Showroom Management System!")
                break
                
            else:
                print("❌ Invalid choice. Please enter 1-13.")
                show_menu()
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except ValueError:
            print("❌ Invalid input. Please enter valid numbers where required.")
            show_menu()
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            show_menu()


if __name__ == "__main__":
    main()