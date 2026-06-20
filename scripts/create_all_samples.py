# scripts/create_all_samples.py

import os
from pathlib import Path

def create_all_samples():
    """Create all sample documents at once"""
    
    docs_dir = Path('docs')
    docs_dir.mkdir(exist_ok=True)
    
    # 1. sample.txt
    with open(docs_dir / 'sample.txt', 'w', encoding='utf-8') as f:
        f.write("""Django is a high-level Python web framework that encourages rapid development and clean, pragmatic design.

A web framework is a software framework designed to support the development of web applications. It provides tools for handling HTTP requests, routing URLs, interacting with databases, and rendering templates.

Django follows the Model-View-Template (MVT) architectural pattern. It includes an Object-Relational Mapping (ORM) system for database operations, an automatic admin interface, and robust security features.""")
    
    print("✅ Created sample.txt")
    
    # 2. employee_handbook.pdf - using reportlab
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        
        c = canvas.Canvas(str(docs_dir / 'employee_handbook.pdf'), pagesize=letter)
        width, height = letter
        c.setFont("Helvetica-Bold", 20)
        c.drawString(100, height - 50, "Employee Handbook 2025")
        c.setFont("Helvetica", 12)
        y = height - 80
        content = [
            "Welcome to Acme Corporation!",
            "",
            "1. LEAVE POLICY",
            "Employees get 15 days paid leave per year.",
            "- Casual Leave: 7 days",
            "- Sick Leave: 8 days",
            "- Privilege Leave: 15 days",
            "",
            "2. WORK HOURS",
            "9:00 AM to 6:00 PM, Monday to Friday",
            "Remote work allowed on Fridays",
        ]
        for line in content:
            c.drawString(100, y, line)
            y -= 20
        c.save()
        print("✅ Created employee_handbook.pdf")
    except Exception as e:
        print(f"⚠️ Could not create PDF: {e}")
    
    # 3. company_policy.docx - using python-docx
    try:
        from docx import Document
        doc = Document()
        doc.add_heading('Acme Corporation - Company Policies', 0)
        doc.add_heading('1. REMOTE WORK', level=1)
        doc.add_paragraph('Remote work allowed on Fridays.')
        doc.add_heading('2. EXPENSES', level=1)
        doc.add_paragraph('Submit expenses within 7 days.')
        doc.save(str(docs_dir / 'company_policy.docx'))
        print("✅ Created company_policy.docx")
    except Exception as e:
        print(f"⚠️ Could not create Word file: {e}")
    
    # 4. sales_data.xlsx - using pandas
    try:
        import pandas as pd
        data = {
            'Order ID': ['ORD-001', 'ORD-002', 'ORD-003'],
            'Customer': ['Rahul', 'Priya', 'Amit'],
            'City': ['Hyderabad', 'Mumbai', 'Bangalore'],
            'Total': [130000, 60000, 150000]
        }
        df = pd.DataFrame(data)
        df.to_excel(docs_dir / 'sales_data.xlsx', index=False)
        print("✅ Created sales_data.xlsx")
    except Exception as e:
        print(f"⚠️ Could not create Excel file: {e}")
    
    # 5. invoice.jpg - using PIL
    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new('RGB', (600, 400), color='white')
        draw = ImageDraw.Draw(img)
        lines = [
            "INVOICE #INV-2025-001",
            "Date: 2025-06-18",
            "",
            "Item: Django Development",
            "Amount: ₹60,000"
        ]
        y = 50
        for line in lines:
            draw.text((50, y), line, fill='black')
            y += 30
        img.save(docs_dir / 'invoice.jpg')
        print("✅ Created invoice.jpg")
    except Exception as e:
        print(f"⚠️ Could not create image: {e}")
    
    print("\n🎉 All sample documents created successfully!")
    print(f"📁 Location: {docs_dir.absolute()}")

if __name__ == "__main__":
    create_all_samples()