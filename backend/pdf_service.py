from fpdf import FPDF
import os
from datetime import datetime

def generate_sanction_letter(name, amount, roi=10.5, tenure=36):
    """
    Generate a professional sanction letter PDF
    
    Args:
        name: Customer name
        amount: Loan amount
        roi: Rate of interest (default 10.5%)
        tenure: Loan tenure in months (default 36)
    
    Returns:
        filename: Name of the generated PDF file
    """
    # Create uploads directory if it doesn't exist
    os.makedirs("uploads/sanction_letters", exist_ok=True)
    
    # Generate unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"sanction_letter_{timestamp}.pdf"
    filepath = os.path.join("uploads", "sanction_letters", filename)
    
    # Create PDF
    pdf = FPDF()
    pdf.add_page()
    
    # Header - Tata Capital Logo Area
    pdf.set_font("Arial", "B", 20)
    pdf.set_text_color(30, 64, 175)  # Tata Capital Blue
    pdf.cell(0, 10, "TATA CAPITAL", 0, 1, "C")
    
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 5, "Tata Capital Financial Services Ltd.", 0, 1, "C")
    pdf.ln(10)
    
    # Date
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 10, f"Date: {datetime.now().strftime('%B %d, %Y')}", 0, 1, "R")
    pdf.ln(5)
    
    # Title
    pdf.set_font("Arial", "B", 16)
    pdf.set_text_color(30, 64, 175)
    pdf.cell(0, 10, "LOAN SANCTION LETTER", 0, 1, "C")
    pdf.ln(10)
    
    # Body
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(0, 0, 0)
    
    pdf.multi_cell(0, 6, f"Dear {name},")
    pdf.ln(5)
    
    pdf.multi_cell(0, 6, 
        "We are pleased to inform you that your personal loan application has been approved. "
        "Below are the details of your sanctioned loan:")
    pdf.ln(5)
    
    # Loan Details Box
    pdf.set_fill_color(240, 248, 255)  # Light blue background
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "LOAN DETAILS", 1, 1, "C", True)
    
    pdf.set_font("Arial", "", 11)
    pdf.cell(90, 8, "Sanctioned Amount:", 1, 0)
    pdf.cell(0, 8, f"Rs. {amount:,.2f}", 1, 1)
    
    pdf.cell(90, 8, "Rate of Interest (ROI):", 1, 0)
    pdf.cell(0, 8, f"{roi}% per annum", 1, 1)
    
    pdf.cell(90, 8, "Loan Tenure:", 1, 0)
    pdf.cell(0, 8, f"{tenure} months", 1, 1)
    
    # Calculate EMI (simple calculation)
    monthly_rate = roi / (12 * 100)
    emi = (amount * monthly_rate * (1 + monthly_rate)**tenure) / ((1 + monthly_rate)**tenure - 1)
    
    pdf.cell(90, 8, "Estimated Monthly EMI:", 1, 0)
    pdf.cell(0, 8, f"Rs. {emi:,.2f}", 1, 1)
    pdf.ln(10)
    
    # Terms and Conditions
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Terms and Conditions:", 0, 1)
    
    pdf.set_font("Arial", "", 10)
    terms = [
        "1. This sanction is valid for 30 days from the date of this letter.",
        "2. The loan is subject to submission of required documents and verification.",
        "3. Processing fees and other charges apply as per the loan agreement.",
        "4. The interest rate is subject to change based on RBI guidelines.",
        "5. Pre-payment charges may apply as per loan terms.",
        "6. Please sign and return the enclosed documents within 7 days."
    ]
    
    for term in terms:
        pdf.multi_cell(0, 6, term)
    
    pdf.ln(10)
    
    # Congratulations message
    pdf.set_font("Arial", "I", 11)
    pdf.set_text_color(234, 88, 12)  # Tata Capital Orange
    pdf.multi_cell(0, 6, 
        "Congratulations on your loan approval! We look forward to serving you.")
    pdf.ln(5)
    
    # Footer
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, 6, "For any queries, please contact us at 1800-209-8800 or email support@tatacapital.com")
    pdf.ln(10)
    
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 10, "Sincerely,", 0, 1)
    pdf.cell(0, 5, "Tata Capital Loan Team", 0, 1)
    
    # Save PDF
    pdf.output(filepath)
    
    return filename
