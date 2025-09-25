# 🚗 Car Showroom Management System

A comprehensive car dealership management system built with Python, using **pandas**, **NumPy**, and **matplotlib**.

## ✨ Features

### 🎯 **Interactive Menu System**
- **13 menu options** for complete showroom management
- Clean, user-friendly interface
- Menu persists after each operation

### 🚗 **Car Management**
- Add new cars to inventory
- Modify car details (price, color, mileage, status)
- Remove cars from inventory
- Advanced search with multiple criteria
- Track car aging and status

### 👥 **Customer Management**
- Add new customers
- Search customer database
- Track customer purchase history

### 💰 **Sales System**
- **Interactive car selling** with guided process
- Record sales with detailed transaction info
- Track commissions and discounts
- Sales analytics and reporting

### 📦 **Inventory Management**
- Inventory alerts (aging cars, low stock, maintenance due)
- Inventory valuation reports
- Bulk status updates
- Aging inventory analysis

### 📊 **Analytics & Visualization**
- Sales trend analysis
- Inventory distribution charts
- Price distribution analysis
- Comprehensive dashboard
- Custom date range reports

### 📁 **Data Management**
- **CSV file support** (primary format)
- JSON backup support
- Export/Import functionality
- Automatic data saving on exit

## 🚀 Quick Start

1. **Run the system:**
   ```bash
   .\.venv\Scripts\python.exe .\car_showroom_complete.py
   ```

2. **First time setup:**
   - Choose option **12** to generate sample data
   - Or start adding your own cars and customers

3. **Daily operations:**
   - Add inventory (option 1)
   - Add customers (option 2)
   - Sell cars interactively (option 7)
   - Generate reports (option 9)

## 📋 Menu Options

| Option | Feature | Description |
|--------|---------|-------------|
| 1 | Add new car | Add vehicles to inventory |
| 2 | Add new customer | Register new customers |
| 3 | Record sale | Quick sale recording |
| 4 | Search cars | Basic car search |
| 5 | View inventory summary | Current inventory status |
| 6 | Generate charts | Create visualizations |
| 7 | **Sell car (Interactive)** | Guided selling process |
| 8 | **Modify car details** | Update car information |
| 9 | **Inventory management** | Advanced inventory tools |
| 10 | **Advanced search** | Multi-criteria search |
| 11 | **Export/Import data** | Data management |
| 12 | **Generate sample data** | Add test data |
| 13 | Exit | Save and close |

## 💾 Data Storage

The system uses **CSV files** as the primary storage format:

- `showroom_data_cars.csv` - Car inventory
- `showroom_data_sales.csv` - Sales records  
- `showroom_data_customers.csv` - Customer database
- `showroom_data_metadata.txt` - System metadata

## 📊 Charts Generated

The system creates various charts in the `charts/` directory:
- Inventory by make
- Sales trends
- Price distribution
- Sales by category
- Comprehensive dashboard

## 🔧 Requirements

- Python 3.7+
- pandas
- numpy
- matplotlib

## 🎯 Key Improvements Made

✅ **No automatic sample data** - Clean startup  
✅ **No automatic chart generation** - Charts on demand  
✅ **Interactive menu always visible** - Better UX  
✅ **CSV as primary format** - Better compatibility  
✅ **Fixed pandas warnings** - Clean operation  
✅ **Enhanced inventory management** - Professional features  

## 🏆 Use Cases

- **Car dealerships** - Complete showroom management
- **Inventory tracking** - Multi-location support
- **Sales analysis** - Performance monitoring
- **Customer management** - Relationship tracking
- **Business reporting** - Data-driven decisions

---

🚗 **Ready to manage your car showroom like a pro!** 🚗