# scripts/create_sample_word.py
from docx import Document

def create_word_doc():
    doc = Document()
    
    # Title
    doc.add_heading('Acme Corporation - Company Policies 2025', 0)
    
    # Remote Work Policy
    doc.add_heading('1. REMOTE WORK POLICY', level=1)
    doc.add_paragraph('All employees are eligible for remote work on Fridays.')
    doc.add_paragraph('Remote work requirements:')
    doc.add_paragraph('- Stable internet connection', style='ListBullet')
    doc.add_paragraph('- Quiet workspace for calls', style='ListBullet')
    doc.add_paragraph('- Available during core hours (10 AM - 4 PM IST)', style='ListBullet')
    
    # Expense Policy
    doc.add_heading('2. EXPENSE REIMBURSEMENT', level=1)
    doc.add_paragraph('Business expenses must be submitted within 7 days.')
    doc.add_paragraph('Approved expenses include:')
    doc.add_paragraph('- Travel (cab, flights, train)', style='ListBullet')
    doc.add_paragraph('- Meals during business travel', style='ListBullet')
    doc.add_paragraph('- Office supplies with manager approval', style='ListBullet')
    
    # Performance Review
    doc.add_heading('3. PERFORMANCE REVIEW', level=1)
    doc.add_paragraph('Annual reviews in January and July.')
    doc.add_paragraph('Rating scale:')
    doc.add_paragraph('- Exceeds Expectations', style='ListBullet')
    doc.add_paragraph('- Meets Expectations', style='ListBullet')
    doc.add_paragraph('- Needs Improvement', style='ListBullet')
    
    # Training
    doc.add_heading('4. TRAINING AND DEVELOPMENT', level=1)
    doc.add_paragraph('Annual learning budget: ₹50,000 per employee.')
    doc.add_paragraph('Approved platforms: Coursera, Udemy, Pluralsight.')
    
    # Code of Conduct
    doc.add_heading('5. CODE OF CONDUCT', level=1)
    doc.add_paragraph('Acme Corporation is committed to:')
    doc.add_paragraph('- Equal opportunity employment', style='ListBullet')
    doc.add_paragraph('- Zero tolerance for harassment', style='ListBullet')
    doc.add_paragraph('- Transparent communication', style='ListBullet')
    
    doc.save('documents/company_policy.docx')
    print("✅ Created company_policy.docx")

if __name__ == "__main__":
    create_word_doc()