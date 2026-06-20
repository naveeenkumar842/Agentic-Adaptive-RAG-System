# scripts/create_sample_image.py
from PIL import Image, ImageDraw, ImageFont

def create_invoice_image():
    # Create a white background
    img = Image.new('RGB', (800, 1000), color='white')
    draw = ImageDraw.Draw(img)
    
    # Use default font
    try:
        font = ImageFont.truetype("arial.ttf", 24)
        font_small = ImageFont.truetype("arial.ttf", 18)
    except:
        font = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    y = 50
    lines = [
        "ACME CORPORATION",
        "INVOICE #INV-2025-001",
        "Date: 2025-06-18",
        "Due Date: 2025-07-18",
        "",
        "Bill To:",
        "TechCorp Solutions",
        "Hyderabad, Telangana",
        "",
        "Item Description          Qty    Price    Total",
        "Django Development        40     ₹1500   ₹60,000",
        "Consulting Services       20     ₹2000   ₹40,000",
        "Cloud Setup               1      ₹15,000 ₹15,000",
        "",
        "Subtotal                         ₹115,000",
        "GST (18%)                       ₹20,700",
        "TOTAL                           ₹135,700",
        "",
        "Payment: Bank Transfer",
        "Account: 1234567890",
        "IFSC: HDFC0001234"
    ]
    
    for line in lines:
        draw.text((50, y), line, fill='black', font=font_small)
        y += 30
    
    img.save('documents/invoice.jpg')
    print("✅ Created invoice.jpg")

if __name__ == "__main__":
    create_invoice_image()