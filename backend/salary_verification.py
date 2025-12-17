import os
import json
from typing import Dict, Optional
from pypdf import PdfReader
from hybrid_ai import HybridAIAgent

class SalaryVerificationService:
    """
    AI-powered salary slip verification service
    - Extracts text from PDF
    - Uses Groq AI to extract salary details
    - Determines loan eligibility
    """
    
    # Loan eligibility criteria
    MINIMUM_SALARY = 25000  # ₹25,000 per month
    MAX_LOAN_MULTIPLIER = 10  # 10x monthly salary
    
    def __init__(self, ai_agent: HybridAIAgent):
        """Initialize with AI agent for intelligent extraction"""
        self.ai_agent = ai_agent
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text content from PDF file
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Extracted text content
            
        Raises:
            Exception: If PDF cannot be read
        """
        try:
            reader = PdfReader(file_path)
            text = ""
            
            # Extract text from all pages
            for page in reader.pages:
                text += page.extract_text() + "\n"
            
            if not text.strip():
                raise Exception("PDF appears to be empty or contains only images")
            
            return text.strip()
        
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    def extract_salary_details(self, pdf_text: str) -> Dict:
        """
        Use AI to extract salary details from PDF text
        
        Args:
            pdf_text: Extracted text from salary slip
            
        Returns:
            Dictionary with extracted details:
            {
                "monthly_salary": float,
                "net_salary": float,
                "name": str,
                "company": str,
                "month": str,
                "year": str,
                "is_valid_salary_slip": bool
            }
        """
        # DEV MODE CHECK
        if os.getenv("DEV_MODE") == "True":
            print(f"[DEV MODE] Skipping AI Salary Extraction, returning mock success.")
            return {
                "is_valid_salary_slip": True,
                "monthly_salary": 150000,
                "net_salary": 135000,
                "name": "Tata Capital User",
                "company": "Tata Capital Demo",
                "month": "December",
                "year": "2024"
            }
        prompt = f"""
You are a salary slip analyzer. Analyze the following text extracted from a PDF and determine if it's a valid salary slip.

Extract the following information:
1. Monthly Gross Salary (before deductions) - the full salary amount
2. Net Salary (take-home pay after deductions)
3. Employee Name
4. Company/Employer Name
5. Month (e.g., "November")
6. Year (e.g., "2024")

IMPORTANT: If this doesn't look like a salary slip (e.g., it's a random document, book, invoice, etc.), set "is_valid_salary_slip" to false.

Return ONLY a JSON object in this exact format (no markdown, no code blocks):
{{
    "is_valid_salary_slip": true or false,
    "monthly_salary": numeric value or null,
    "net_salary": numeric value or null,
    "name": "text" or null,
    "company": "text" or null,
    "month": "text" or null,
    "year": "text" or null
}}

Salary Slip Text:
{pdf_text[:2000]}
"""

        try:
            # Use AI agent to extract information
            response = self.ai_agent.chat(
                user_input=prompt,
                system_prompt="You are a salary slip data extractor. Return only valid JSON.",
                max_tokens=300,
                temperature=0.1  # Low temperature for consistent extraction
            )
            
            # Clean response (remove markdown code blocks if present)
            response = response.replace("```json", "").replace("```", "").strip()
            
            # Parse JSON response
            extracted_data = json.loads(response)
            
            # Validate required fields
            if not isinstance(extracted_data.get("is_valid_salary_slip"), bool):
                extracted_data["is_valid_salary_slip"] = False
            
            return extracted_data
        
        except json.JSONDecodeError as e:
            print(f"[ERROR] Failed to parse AI response as JSON: {response}")
            return {
                "is_valid_salary_slip": False,
                "monthly_salary": None,
                "net_salary": None,
                "name": None,
                "company": None,
                "month": None,
                "year": None,
                "error": "Failed to parse salary information"
            }
        except Exception as e:
            print(f"[ERROR] Salary extraction failed: {str(e)}")
            return {
                "is_valid_salary_slip": False,
                "monthly_salary": None,
                "net_salary": None,
                "name": None,
                "company": None,
                "month": None,
                "year": None,
                "error": str(e)
            }
    
    def check_eligibility(self, monthly_salary: float, requested_loan: float) -> Dict:
        """
        Check if the applicant is eligible for the requested loan amount
        
        Args:
            monthly_salary: Monthly gross salary in rupees
            requested_loan: Requested loan amount in rupees
            
        Returns:
            Dictionary with eligibility information:
            {
                "eligible": bool,
                "max_loan_amount": float,
                "reason": str
            }
        """
        # Calculate maximum eligible loan
        max_loan = monthly_salary * self.MAX_LOAN_MULTIPLIER
        
        # Check minimum salary requirement
        if monthly_salary < self.MINIMUM_SALARY:
            return {
                "eligible": False,
                "max_loan_amount": max_loan,
                "reason": f"Monthly salary ₹{monthly_salary:,.0f} is below the minimum requirement of ₹{self.MINIMUM_SALARY:,.0f}"
            }
        
        # Check if requested loan is within limits
        if requested_loan > max_loan:
            return {
                "eligible": False,
                "max_loan_amount": max_loan,
                "reason": f"Requested loan ₹{requested_loan:,.0f} exceeds maximum eligible amount of ₹{max_loan:,.0f} (10x monthly salary)"
            }
        
        # Eligible!
        return {
            "eligible": True,
            "max_loan_amount": max_loan,
            "reason": f"Eligible for loan up to ₹{max_loan:,.0f}"
        }
    
    def verify_salary_slip(self, file_path: str, requested_loan: float) -> Dict:
        """
        Main verification method - combines PDF extraction, AI analysis, and eligibility check
        
        Args:
            file_path: Path to uploaded salary slip PDF
            requested_loan: Requested loan amount in rupees
            
        Returns:
            Complete verification result:
            {
                "success": bool,
                "valid_salary_slip": bool,
                "extracted_details": dict,
                "eligibility": dict,
                "error": str (if failed)
            }
        """
        try:
            # Step 1: Extract text from PDF
            print(f"[VERIFY] Extracting text from PDF...")
            pdf_text = self.extract_text_from_pdf(file_path)
            
            # Step 2: Use AI to extract salary details
            print(f"[VERIFY] Analyzing salary slip with AI...")
            extracted_details = self.extract_salary_details(pdf_text)
            
            # Step 3: Check if it's a valid salary slip
            if not extracted_details.get("is_valid_salary_slip"):
                return {
                    "success": False,
                    "valid_salary_slip": False,
                    "extracted_details": extracted_details,
                    "eligibility": None,
                    "error": "This doesn't appear to be a valid salary slip. Please upload a proper salary slip document."
                }
            
            # Step 4: Check if we got the salary amount
            monthly_salary = extracted_details.get("monthly_salary")
            if not monthly_salary or monthly_salary <= 0:
                return {
                    "success": False,
                    "valid_salary_slip": True,
                    "extracted_details": extracted_details,
                    "eligibility": None,
                    "error": "Unable to extract salary amount from the slip. Please ensure the document is clear and readable."
                }
            
            # Step 5: Check loan eligibility
            print(f"[VERIFY] Checking eligibility (Salary: ₹{monthly_salary:,.0f}, Loan: ₹{requested_loan:,.0f})...")
            eligibility = self.check_eligibility(monthly_salary, requested_loan)
            
            return {
                "success": True,
                "valid_salary_slip": True,
                "extracted_details": extracted_details,
                "eligibility": eligibility,
                "error": None
            }
        
        except Exception as e:
            print(f"[ERROR] Verification failed: {str(e)}")
            return {
                "success": False,
                "valid_salary_slip": False,
                "extracted_details": None,
                "eligibility": None,
                "error": f"Verification failed: {str(e)}"
            }
