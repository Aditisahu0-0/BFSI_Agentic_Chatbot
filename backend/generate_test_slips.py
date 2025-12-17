from fpdf import FPDF
import os
from datetime import datetime

class SalarySlipGenerator:
    """Generate realistic salary slip PDFs for testing"""
    
    def __init__(self):
        self.output_dir = "test_salary_slips"
        os.makedirs(self.output_dir, exist_ok=True)
    
    def generate_salary_slip(self, employee_data):
        """
        Generate a salary slip PDF
        
        Args:
            employee_data: dict with keys:
                - name, employee_id, designation, department, company
                - basic_salary, hra, special_allowance, pf, tax
                - month, year
        """
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        
        # Header - Company Name
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, employee_data["company"], ln=True, align="C")
        
        # Salary Slip Title
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, "SALARY SLIP", ln=True, align="C")
        pdf.ln(5)
        
        # Month and Year
        pdf.set_font("Arial", "", 11)
        pdf.cell(0, 8, f"Month: {employee_data['month']} {employee_data['year']}", ln=True, align="C")
        pdf.ln(5)
        
        # Employee Details Section
        pdf.set_font("Arial", "B", 11)
        pdf.cell(0, 8, "Employee Details", ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        
        pdf.set_font("Arial", "", 10)
        pdf.cell(95, 6, f"Name: {employee_data['name']}", border=0)
        pdf.cell(95, 6, f"Employee ID: {employee_data['employee_id']}", border=0, ln=True)
        
        pdf.cell(95, 6, f"Designation: {employee_data['designation']}", border=0)
        pdf.cell(95, 6, f"Department: {employee_data['department']}", border=0, ln=True)
        pdf.ln(5)
        
        # Earnings Section
        pdf.set_font("Arial", "B", 11)
        pdf.cell(0, 8, "Earnings", ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        
        # Calculate earnings
        basic = employee_data['basic_salary']
        hra = employee_data['hra']
        special = employee_data['special_allowance']
        gross = basic + hra + special
        
        pdf.set_font("Arial", "", 10)
        pdf.cell(95, 6, "Basic Salary", border=0)
        pdf.cell(95, 6, f"Rs. {basic:,.2f}", border=0, align="R", ln=True)
        
        pdf.cell(95, 6, "House Rent Allowance (HRA)", border=0)
        pdf.cell(95, 6, f"Rs. {hra:,.2f}", border=0, align="R", ln=True)
        
        pdf.cell(95, 6, "Special Allowance", border=0)
        pdf.cell(95, 6, f"Rs. {special:,.2f}", border=0, align="R", ln=True)
        
        pdf.set_font("Arial", "B", 10)
        pdf.cell(95, 6, "Gross Salary", border=0)
        pdf.cell(95, 6, f"Rs. {gross:,.2f}", border=0, align="R", ln=True)
        pdf.ln(5)
        
        # Deductions Section
        pdf.set_font("Arial", "B", 11)
        pdf.cell(0, 8, "Deductions", ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        
        pf = employee_data['pf']
        tax = employee_data['tax']
        total_deductions = pf + tax
        
        pdf.set_font("Arial", "", 10)
        pdf.cell(95, 6, "Provident Fund (PF)", border=0)
        pdf.cell(95, 6, f"Rs. {pf:,.2f}", border=0, align="R", ln=True)
        
        pdf.cell(95, 6, "Income Tax (TDS)", border=0)
        pdf.cell(95, 6, f"Rs. {tax:,.2f}", border=0, align="R", ln=True)
        
        pdf.set_font("Arial", "B", 10)
        pdf.cell(95, 6, "Total Deductions", border=0)
        pdf.cell(95, 6, f"Rs. {total_deductions:,.2f}", border=0, align="R", ln=True)
        pdf.ln(5)
        
        # Net Salary
        net_salary = gross - total_deductions
        
        pdf.set_font("Arial", "B", 12)
        pdf.set_fill_color(200, 220, 255)
        pdf.cell(95, 8, "Net Salary (Take Home)", border=1, fill=True)
        pdf.cell(95, 8, f"Rs. {net_salary:,.2f}", border=1, align="R", fill=True, ln=True)
        pdf.ln(10)
        
        # Footer
        pdf.set_font("Arial", "I", 9)
        pdf.cell(0, 6, "This is a system-generated salary slip and does not require a signature.", ln=True, align="C")
        pdf.cell(0, 6, f"Generated on: {datetime.now().strftime('%d-%b-%Y')}", ln=True, align="C")
        
        # Save PDF
        filename = f"{employee_data['name'].replace(' ', '_')}_{employee_data['month']}{employee_data['year']}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        pdf.output(filepath)
        
        print(f"✅ Generated: {filename}")
        print(f"   Gross Salary: Rs. {gross:,.2f}")
        print(f"   Net Salary: Rs. {net_salary:,.2f}")
        print(f"   Max Loan Eligible (10x): Rs. {gross * 10:,.2f}\n")
        
        return filepath

def main():
    generator = SalarySlipGenerator()
    
    # Test Case 1: High Earner - Definitely Eligible
    employee1 = {
        "name": "Priya Sharma",
        "employee_id": "EMP001234",
        "designation": "Senior Software Engineer",
        "department": "Technology",
        "company": "Tech Solutions Pvt. Ltd.",
        "basic_salary": 40000,
        "hra": 16000,
        "special_allowance": 9000,
        "pf": 4800,
        "tax": 5200,
        "month": "November",
        "year": "2024"
    }
    
    # Test Case 2: Medium Earner - Moderately Eligible  
    employee2 = {
        "name": "Rahul Kumar",
        "employee_id": "EMP005678",
        "designation": "Marketing Executive",
        "department": "Sales & Marketing",
        "company": "Global Enterprises India Ltd.",
        "basic_salary": 25000,
        "hra": 10000,
        "special_allowance": 5000,
        "pf": 3000,
        "tax": 2000,
        "month": "November",
        "year": "2024"
    }
    
    # Test Case 3: Low Earner - Below Minimum (Should be REJECTED)
    employee3 = {
        "name": "Amit Verma",
        "employee_id": "EMP009012",
        "designation": "Junior Assistant",
        "department": "Administration",
        "company": "Retail Chain Pvt. Ltd.",
        "basic_salary": 12000,
        "hra": 4800,
        "special_allowance": 3200,
        "pf": 1440,
        "tax": 500,
        "month": "November",
        "year": "2024"
    }
    
    # Test Case 4: Edge Case - Just at Minimum Threshold
    employee4 = {
        "name": "Sneha Patel",
        "employee_id": "EMP003456",
        "designation": "Customer Service Representative",
        "department": "Customer Support",
        "company": "BPO Services India Pvt. Ltd.",
        "basic_salary": 15000,
        "hra": 6000,
        "special_allowance": 4000,
        "pf": 1800,
        "tax": 1000,
        "month": "November",
        "year": "2024"
    }
    
    print("=" * 60)
    print("GENERATING TEST SALARY SLIPS")
    print("=" * 60)
    print()
    
    print("📄 Test Case 1: HIGH EARNER (Eligible for Large Loans)")
    generator.generate_salary_slip(employee1)
    
    print("📄 Test Case 2: MEDIUM EARNER (Eligible for Moderate Loans)")
    generator.generate_salary_slip(employee2)
    
    print("📄 Test Case 3: LOW EARNER (SHOULD BE REJECTED - Below ₹25,000)")
    generator.generate_salary_slip(employee3)
    
    print("📄 Test Case 4: EDGE CASE (At Minimum Threshold)")
    generator.generate_salary_slip(employee4)
    
    print("=" * 60)
    print(f"✅ All salary slips saved in: {generator.output_dir}/")
    print("=" * 60)
    print()
    print("TESTING GUIDE:")
    print("-" * 60)
    print("1. Start your backend server")
    print("2. Use these PDFs to test the /upload endpoint")
    print("3. Expected results:")
    print("   • Priya Sharma: APPROVED (₹65,000 salary, max loan ₹6.5L)")
    print("   • Rahul Kumar: APPROVED (₹40,000 salary, max loan ₹4L)")
    print("   • Amit Verma: REJECTED (₹20,000 salary, below minimum)")
    print("   • Sneha Patel: APPROVED (₹25,000 salary, max loan ₹2.5L)")
    print("=" * 60)

if __name__ == "__main__":
    main()
