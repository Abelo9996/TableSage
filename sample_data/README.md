# Sample Data for TableSage

This directory contains example CSV files for testing TableSage.

## Files

### employees.csv
Sample HR dataset with employee information:
- 20 rows
- Columns: id, name, age, department, salary, years_experience, performance_score, city, email
- Good for: Classification (department prediction), regression (salary prediction)

### sales.csv
Sample sales transaction data:
- 15 rows  
- Columns: date, product, category, sales, quantity, region, customer_type
- Good for: Sales prediction, categorical analysis

## Usage

1. Start the TableSage backend
2. Navigate to the frontend
3. Upload one of these CSV files
4. Explore the profiling, cleaning suggestions, and ML capabilities

## Creating Your Own

TableSage works best with CSV files that have:
- At least 10-20 rows
- Mix of numeric and categorical columns
- A clear target variable for ML modeling
- Some missing values or outliers (optional, for cleaning suggestions)
