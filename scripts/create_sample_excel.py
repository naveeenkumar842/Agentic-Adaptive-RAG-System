# scripts/create_sample_excel.py
import pandas as pd

def create_excel():
    # Create sample data
    data = {
        'Order ID': ['ORD-001', 'ORD-002', 'ORD-003', 'ORD-004', 'ORD-005'],
        'Customer': ['Rahul Sharma', 'Priya Patel', 'Amit Kumar', 'Sneha Reddy', 'Vikram Singh'],
        'City': ['Hyderabad', 'Mumbai', 'Bangalore', 'Chennai', 'Hyderabad'],
        'Product': ['Laptop Pro', 'Office Chair', 'Monitor', 'Keyboard', 'Mouse'],
        'Quantity': [2, 5, 10, 15, 20],
        'Price': [65000, 12000, 15000, 3000, 1500],
        'Total': [130000, 60000, 150000, 45000, 30000]
    }
    
    df = pd.DataFrame(data)
    
    # Add summary sheet
    summary = pd.DataFrame({
        'Metric': ['Total Orders', 'Total Revenue', 'Average Order Value', 'Unique Customers'],
        'Value': [5, 385000, 77000, 5]
    })
    
    # Write to Excel
    with pd.ExcelWriter('documents/sales_data.xlsx') as writer:
        df.to_excel(writer, sheet_name='Sales', index=False)
        summary.to_excel(writer, sheet_name='Summary', index=False)
    
    print("✅ Created sales_data.xlsx")

if __name__ == "__main__":
    create_excel()