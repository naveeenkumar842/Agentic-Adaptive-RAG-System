# scripts/create_sample_pdf.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_handbook_pdf():
    c = canvas.Canvas("documents/employee_handbook.pdf", pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 20)
    c.drawString(100, height - 50, "Employee Handbook 2025")
    
    # Content (simplified for space)
    c.setFont("Helvetica", 12)
    y = height - 80
    lines = [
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
        "",
        "3. CODE OF CONDUCT",
        "Respect colleagues and clients",
        "Maintain confidentiality",
        "Follow security protocols"
    ]
    
    for line in lines:
        c.drawString(100, y, line)
        y -= 20
        if y < 50:
            c.showPage()
            y = height - 50
    
    c.save()
    print("✅ Created employee_handbook.pdf")

if __name__ == "__main__":
    create_handbook_pdf()