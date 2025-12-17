import os
import json
import re
import random
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv
from mock_data import get_customer_by_mobile, get_credit_score
from hybrid_ai import HybridAIAgent

load_dotenv()

# Initialize Hybrid AI Agent (Groq + Gemini fallback + caching)
ai_agent = HybridAIAgent()

# Global session storage
SESSIONS = {}

class AgentOrchestrator:
    """
    Master agent that orchestrates the conversation flow through multiple stages:
    1. Greeting
    2. Negotiation (loan amount & tenure)
    3. Verification (name & phone -> email & OTP)
    4. Underwriting (credit check & decision)
    5. Closing (approval/rejection)
    """
    
    STAGES = ["greeting", "negotiation", "verification", "kyc", "underwriting", "closing"]
    
    def __init__(self, session_id):
        self.session_id = session_id
        
        # Initialize session if it doesn't exist
        if session_id not in SESSIONS:
            SESSIONS[session_id] = {
                "stage": "greeting",
                "data": {
                    "loan_amount": None,
                    "tenure": None,
                    "name": None,
                    "phone": None,
                    "email": None,
                    "otp": None,
                    "otp_verified": False,
                    "customer_info": None,
                    "credit_score": None,
                    "decision": None,
                    "salary_slip_uploaded": False,
                    "salary_verification": None,  # Store verification results
                    "sanction_letter": None,
                    "kyc_step": "pan", # pan -> aadhaar -> video -> done
                    "kyc_pan": None,
                    "kyc_aadhaar": None,
                    "kyc_video_verified": False,
                    "kyc_pan_path": None,
                    "kyc_aadhaar_path": None
                },
                "history": []
            }
        
        self.session = SESSIONS[session_id]
    
    def run_agent_logic(self, user_input):
        """
        Main orchestration logic - routes to appropriate agent based on stage
        """
        current_stage = self.session["stage"]
        
        # Add user message to history
        self.session["history"].append({
            "role": "user",
            "content": user_input
        })

        # ... (Same name/phone extraction logic as before) ...
        # (For brevity, I'm assuming the existing code handles this part well or I can keep it intact by careful replacement)
        # To avoid deleting the massive extraction block, I'll rely on the fact that I'm replacing the method start.
        # Wait, the tool requires contextual replacement. Since run_agent_logic is huge, I will only replace the routing block.
    
    # ... Skipping to routing part in next chunk ...

    def update_kyc_data(self, doc_type, data, file_path):
        """Update session with KYC data from Vision AI"""
        if doc_type == "pan":
            self.session["data"]["kyc_pan"] = data
            self.session["data"]["kyc_pan_path"] = file_path
            self.session["data"]["kyc_step"] = "aadhaar" # Move to next step
        elif doc_type == "aadhaar":
            self.session["data"]["kyc_aadhaar"] = data
            self.session["data"]["kyc_aadhaar_path"] = file_path
            self.session["data"]["kyc_step"] = "video" # Move to next step
            
    def mark_kyc_complete(self):
        """Mark KYC as fully complete"""
        self.session["data"]["kyc_video_verified"] = True
        self.session["data"]["kyc_step"] = "done"
        self.session["stage"] = "underwriting"

    def _kyc_agent(self, user_input):
        """Handle KYC Document Uploads"""
        step = self.session["data"].get("kyc_step", "pan")
        
        if step == "pan":
            return "Please upload your PAN Card for identity verification.", "upload_pan"
        
        elif step == "aadhaar":
            # Check if we just finished PAN
            if self.session["data"].get("kyc_pan"):
                pan_name = self.session["data"]["kyc_pan"].get("name", "Customer")
                return f"Thank you. verified PAN for {pan_name}. Now, please upload your Aadhaar Card.", "upload_aadhaar"
            return "Please upload your Aadhaar Card.", "upload_aadhaar"
            
        elif step == "video":
             if self.session["data"].get("kyc_aadhaar"):
                return "Aadhaar verified. Final step: Please upload a short video of yourself turning your head LEFT and RIGHT to verify liveness.", "upload_video"
             return "Please upload verification video.", "upload_video"
             
        elif step == "done":
            # Just in case we land here
            self.session["stage"] = "underwriting"
            return self._underwriting_agent(user_input)
            
        return "Please complete the KYC process.", "upload_pan"


    
    def run_agent_logic(self, user_input):
        """
        Main orchestration logic - routes to appropriate agent based on stage
        """
        current_stage = self.session["stage"]
        
        # Add user message to history
        self.session["history"].append({
            "role": "user",
            "content": user_input
        })
        
        # GLOBAL: Always check for name/phone in input and update if found
        # This allows users to correct their info anytime, with or without "change" keyword
        new_name = self._extract_name(user_input)
        new_phone = self._extract_phone(user_input)
        
        # Check if this is an explicit update request
        update_keywords = ['change', 'update', 'correct', 'modify', 'sorry']
        is_update_request = any(keyword in user_input.lower() for keyword in update_keywords)
        
        # Detect if user is trying to update after already being verified
        update_detected = False
        
        # Get current stage to determine if we should allow name changes
        customer_verified = self.session["data"].get("customer_info") is not None
        
        # Update name if extracted AND appropriate conditions
        if new_name:
            current_name = self.session["data"].get("name")
            
            # Allow update only if:
            # 1. No name set yet (first time), OR
            # 2. Explicit update request (change/update keywords), OR  
            # 3. Different name AND customer not yet verified (still in negotiation/verification)
            should_update = (
                not current_name or  # No name yet
                is_update_request or  # Explicit update request
                (new_name != current_name and not customer_verified)  # Different name, not verified yet
            )
            
            if should_update:
                print(f"[UPDATE] Name changed from '{current_name}' to '{new_name}'")
                self.session["data"]["name"] = new_name
                # Only reset if we were beyond verification
                if current_name and self.session["stage"] in ["underwriting", "closing"]:
                    self.session["stage"] = "verification"
                    self.session["data"]["customer_info"] = None
                    self.session["data"]["otp_verified"] = False # Reset OTP
                    update_detected = True
            elif new_name != current_name and customer_verified:
                # Prevent accidental name change after verification
                print(f"[BLOCKED] Ignoring name extraction '{new_name}' - customer already verified as '{current_name}'")
                    
        # Update phone if extracted AND (it's different OR it's an update request)
        if new_phone:
            current_phone = self.session["data"].get("phone")
            
            # Same logic as name
            should_update = (
                not current_phone or
                is_update_request or
                (new_phone != current_phone and not customer_verified)
            )
            
            if should_update:
                print(f"[UPDATE] Phone changed from '{current_phone}' to '{new_phone}'")
                self.session["data"]["phone"] = new_phone
                # Only reset if we were beyond verification
                if current_phone and self.session["stage"] in ["underwriting", "closing"]:
                    self.session["stage"] = "verification"
                    self.session["data"]["customer_info"] = None
                    self.session["data"]["otp_verified"] = False # Reset OTP
                    update_detected = True
            elif new_phone != current_phone and customer_verified:
                print(f"[BLOCKED] Ignoring phone extraction '{new_phone}' - customer already verified with '{current_phone}'")
        
        # If this was an explicit update request and we're already in verification or beyond
        # Handle it specially to acknowledge the update without asking everything again
        if update_detected and is_update_request:
            loan_amt = self.session["data"].get("loan_amount")
            tenure = self.session["data"].get("tenure")
            
            # Verify with new details
            response, action = self._verification_agent(user_input)
            
            # Add agent response to history
            self.session["history"].append({
                "role": "assistant",
                "content": response
            })
            
            return {
                "agent_response": response,
                "current_stage": self.session["stage"],
                "action_required": action,
                "session_data": self.session["data"]
            }
        
        # Route to appropriate agent
        if current_stage == "greeting":
            response, action = self._greeting_agent(user_input)
        elif current_stage == "negotiation":
            response, action = self._sales_agent(user_input)
        elif current_stage == "verification":
            response, action = self._verification_agent(user_input)
        elif current_stage == "kyc":
            response, action = self._kyc_agent(user_input)
        elif current_stage == "underwriting":
            response, action = self._underwriting_agent(user_input)
        elif current_stage == "closing":
            response, action = self._closing_agent(user_input)
        else:
            response = "I'm sorry, something went wrong. Let's start over."
            action = None
            self.session["stage"] = "greeting"
        
        # Add agent response to history
        self.session["history"].append({
            "role": "assistant",
            "content": response
        })
        
        return {
            "agent_response": response,
            "current_stage": self.session["stage"],
            "action_required": action,
            "session_data": self.session["data"]
        }
    
    def _greeting_agent(self, user_input):
        """Initial greeting and introduction - AI-powered"""
        
        # SMART: Extract loan details if user provides them in the first message
        amount = self._extract_amount(user_input)
        tenure = self._extract_tenure(user_input)
        
        if amount:
            self.session["data"]["loan_amount"] = amount
            print(f"[EXTRACTED in greeting] Loan amount: ₹{amount:,}")
        if tenure:
            self.session["data"]["tenure"] = tenure
            print(f"[EXTRACTED in greeting] Tenure: {tenure} months ({tenure//12} years)")
        
        # Check if we have both amount and tenure from this first message
        has_both = self.session["data"]["loan_amount"] and self.session["data"]["tenure"]
        
        if has_both:
            # User provided everything! Move directly to verification
            self.session["stage"] = "verification"
            
            loan_amt = self.session["data"]["loan_amount"]
            loan_tenure_months = self.session["data"]["tenure"]
            loan_tenure_years = loan_tenure_months // 12
            
            print(f"[GREETING→VERIFICATION] User provided all loan details upfront")
            
            # Acknowledge and ask for verification
            system_prompt = f"""You are a Tata Capital loan assistant.
            The customer has requested:
            - Loan Amount: ₹{loan_amt:,} ({loan_amt//100000} lakhs)
            - Tenure: {loan_tenure_years} years
            
            CRITICAL INSTRUCTIONS:
            1. Warmly acknowledge their loan request
            2. Ask ONLY for their full name and mobile number
            3. DO NOT ask for: ID proof, address, DOB, PAN, email, or any other documents
            4. DO NOT mention address verification or ID proof verification
            
            Example: "Namaste! Thank you for considering Tata Capital for your ₹{loan_amt//100000} lakh loan. To proceed, may I have your full name and mobile number?"
            
            Keep it under 30 words. Be professional and direct."""
            
            response = ai_agent.chat(user_input, system_prompt, max_tokens=150, temperature=0.6)
            return response, None
        else:
            # Check if user is asking about max loan (same logic as sales agent)
            max_loan_queries = ['how much can i get', 'maximum', 'max loan', 'maximum loan', 
                               'how much eligible', 'what is my limit', 'my limit']
            is_asking_max_loan = any(query in user_input.lower() for query in max_loan_queries)
            
            if is_asking_max_loan:
                # User wants to know their max loan
                has_name = self.session["data"].get("name")
                has_phone = self.session["data"].get("phone")
                
                print(f"[GREETING - MAX LOAN] Name: {has_name}, Phone: {has_phone}")
                
                if has_name and has_phone:
                    # We have identity - show limit!
                    customer = get_customer_by_mobile(has_phone)
                    
                    if customer:
                        credit_score = get_credit_score(has_phone)
                        pre_approved = customer["pre_approved_limit"]
                        max_with_slip = pre_approved * 2
                        customer_name = customer["name"]
                        
                        print(f"[GREETING - MAX LOAN] Customer: {customer_name}, Pre-approved: ₹{pre_approved:,}")
                        
                        # Move to negotiation and show limit
                        self.session["stage"] = "negotiation"
                        
                        system_prompt = f"""You are a Tata Capital loan assistant.
                        Customer: {customer_name}
                        Credit Score: {credit_score}
                        Pre-approved Limit: ₹{pre_approved:,} ({pre_approved//100000} lakhs)
                        Maximum with Salary Slip: ₹{max_with_slip:,} ({max_with_slip//100000} lakhs)
                        
                        CRITICAL: Use customer name {customer_name} exactly.
                        
                        Tell them their pre-approved limit and maximum with salary slip, then ask how much they'd like.
                        
                        Example: "Great news, {customer_name}! Your pre-approved loan limit is ₹{pre_approved//100000} lakhs (instant approval). With your salary slip, you can get up to ₹{max_with_slip//100000} lakhs. How much would you like to borrow and for how many years?"
                        
                        Keep under 40 words."""
                        
                        response = ai_agent.chat(user_input, system_prompt, max_tokens=200, temperature=0.6)
                        return response, None
                    else:
                        # Phone not in database
                        system_prompt = """You are a Tata Capital assistant.
                        The mobile number isn't in our system.
                        
                        Ask for correct registered mobile number.
                        Keep under 20 words."""
                        
                        response = ai_agent.chat(user_input, system_prompt, max_tokens=120, temperature=0.6)
                        return response, None
                else:
                    # Missing name or phone - ask for them
                    system_prompt = """You are a Tata Capital assistant.
                    Customer asks about maximum loan.
                    
                    Explain you need their name and 10-digit mobile number to check.
                    Example: "I'd be happy to check! May I have your full name and 10-digit mobile number?"
                    
                    Keep under 25 words."""
                    
                    response = ai_agent.chat(user_input, system_prompt, max_tokens=150, temperature=0.6)
                    return response, None
            
            # Standard greeting, move to negotiation
            system_prompt = """You are a friendly Tata Capital loan assistant. 
            Greet the user warmly and ask them about their personal loan requirements.
            Keep it brief (under 40 words), professional, and encouraging.
            Mention that you can help them get quick personal loan approval."""
            
            response = ai_agent.chat(user_input, system_prompt, max_tokens=150, temperature=0.8)
            
            # Move to negotiation stage
            self.session["stage"] = "negotiation"
            
            return response, None
    
    def _sales_agent(self, user_input):
        """Negotiate loan amount and tenure - AI-powered with extraction"""
        
        # FEATURE: Check if user is asking about maximum loan amount
        max_loan_queries = ['how much can i get', 'maximum', 'max loan', 'maximum loan', 
                           'how much eligible', 'what is my limit', 'my limit']
        is_asking_max_loan = any(query in user_input.lower() for query in max_loan_queries)
        
        if is_asking_max_loan:
            # Need their name and phone to check limit
            has_name = self.session["data"].get("name")
            has_phone = self.session["data"].get("phone")
            
            print(f"[MAX LOAN QUERY] Checking session - Name: {has_name}, Phone: {has_phone}")
            
            if not has_name or not has_phone:
                print(f"[MAX LOAN QUERY] Missing data - asking for identity")
                # Ask for identity first
                system_prompt = """You are a Tata Capital loan assistant.
                The customer is asking about their maximum eligible loan amount.
                
                IMPORTANT: Explain that you need to verify their identity first to check their limit.
                Ask for their full name and mobile number.
                Example: "I'd be happy to help you with that! To check your pre-approved loan limit, I'll need to verify your identity first. May I have your full name and mobile number?"
                Keep it under 30 words. Be helpful."""
                
                response = ai_agent.chat(user_input, system_prompt, max_tokens=150, temperature=0.7)
                return response, None
            else:
                # Get customer info to show limit
                customer = get_customer_by_mobile(has_phone)
                
                if customer:
                    credit_score = get_credit_score(has_phone)
                    pre_approved = customer["pre_approved_limit"]
                    max_with_slip = pre_approved * 2  # Up to 2x with salary slip
                    customer_name = customer["name"]  # Use name from database, not session!
                    
                    print(f"[MAX LOAN QUERY] Customer: {customer_name}, Phone: {has_phone}")
                    print(f"[MAX LOAN QUERY] Pre-approved: ₹{pre_approved:,}, Max with slip: ₹{max_with_slip:,}")
                    
                    # AI-powered helpful response - CRITICAL: Use database name, not session name!
                    system_prompt = f"""You are a Tata Capital loan assistant.
                    Customer: {customer_name}
                    Credit Score: {credit_score}
                    Pre-approved Limit: ₹{pre_approved:,} ({pre_approved//100000} lakhs)
                    Maximum with Salary Slip: ₹{max_with_slip:,} ({max_with_slip//100000} lakhs)
                    
                    CRITICAL: Use the customer name EXACTLY as provided: {customer_name}
                    
                    IMPORTANT: 
                    1. Warmly inform them of their pre-approved limit (instant approval, no documents)
                    2. Mention they can get up to 2x that amount with a salary slip
                    3. Ask them how much they'd like to borrow and for how many years
                    
                    Example: "Great news, {customer_name}! Your pre-approved loan limit is ₹{pre_approved//100000} lakhs (instant approval). With your salary slip, you can get up to ₹{max_with_slip//100000} lakhs. How much would you like to borrow and for how many years?"
                    
                    Keep it under 40 words. Be encouraging and helpful."""
                    
                    response = ai_agent.chat(user_input, system_prompt, max_tokens=200, temperature=0.6)
                    return response, None
                else:
                    # Phone not found
                    system_prompt = """You are a Tata Capital verification agent.
                    The mobile number is not in our system.
                    
                    Politely ask for the correct registered mobile number.
                    Keep it under 20 words."""
                    
                    response = ai_agent.chat(user_input, system_prompt, max_tokens=120, temperature=0.6)
                    return response, None
        
        # Extract data first (keep the accurate extraction logic)
        amount = self._extract_amount(user_input)
        tenure = self._extract_tenure(user_input)
        
        # CONTEXT-AWARE: Check what was last asked
        # If user provides just a number, interpret based on what we're missing
        has_amount = self.session["data"]["loan_amount"]
        has_tenure = self.session["data"]["tenure"]
        
        # If just a standalone number and we asked for tenure, treat it as years
        if not amount and not tenure:
            # Look for standalone number (no units)
            standalone_match = re.search(r'^\s*(\d+)\s*$', user_input.strip())
            if standalone_match:
                num = int(standalone_match.group(1))
                
                # If we have amount but not tenure, interpret as years
                if has_amount and not has_tenure:
                    if 1 <= num <= 7:  # Reasonable years: 1-7
                        tenure = num * 12  # Convert to months
                        print(f"[CONTEXT] Interpreted '{num}' as {num} years ({tenure} months)")
                    elif 6 <= num <= 84:  # Already in months
                        tenure = num
                        print(f"[CONTEXT] Interpreted '{num}' as {num} months")
                
                # If we have tenure but not amount, interpret as lakhs
                elif has_tenure and not has_amount:
                    if num >= 1:  # Assume lakhs
                        amount = num * 100000
                        print(f"[CONTEXT] Interpreted '{num}' as ₹{num} lakhs")
        
        # Update session data
        if amount:
            self.session["data"]["loan_amount"] = amount
            print(f"[EXTRACTED] Loan amount: ₹{amount:,}")
        if tenure:
            self.session["data"]["tenure"] = tenure
            print(f"[EXTRACTED] Tenure: {tenure} months ({tenure//12} years)")
        
        # CHECK IMMEDIATELY: If we NOW have both (after extraction), move to verification
        current_amount = self.session["data"]["loan_amount"]
        current_tenure = self.session["data"]["tenure"]
        
        if current_amount and current_tenure:
            # SUCCESS! We have everything
            self.session["stage"] = "verification"
            
            loan_amt = current_amount
            loan_tenure_months = current_tenure
            loan_tenure_years = loan_tenure_months // 12
            
            print(f"[SUCCESS] Have both: ₹{loan_amt:,} for {loan_tenure_years} years")
            
            # SMART CHECK: Do we also have name and phone already?
            has_name = self.session["data"].get("name")
            has_phone = self.session["data"].get("phone")
            
            if has_name and has_phone:
                # We have EVERYTHING - skip verification, go straight to underwriting!
                print(f"[SMART SKIP] Already have name ({has_name}) and phone ({has_phone})")
                print(f"[SMART SKIP] Skipping verification, moving directly to underwriting")
                
                # Verify customer exists
                customer = get_customer_by_mobile(has_phone)
                if customer:
                    self.session["data"]["customer_info"] = customer
                    self.session["stage"] = "underwriting"
                    
                    # Let underwriting handle it
                    return self._underwriting_agent(user_input)
                else:
                    # Phone not in database - need to collect correct info
                    self.session["stage"] = "verification"
                    system_prompt = """You are a Tata Capital verification agent.
                    The mobile number is not found in our system.
                    
                    Politely ask for the correct registered mobile number.
                    Keep it under 20 words."""
                    
                    response = ai_agent.chat(user_input, system_prompt, max_tokens=120, temperature=0.6)
                    return response, None
            
            # Don't have name/phone yet - ask for them
            # Direct confirmation message - no AI hallucination
            system_prompt = f"""You are a Tata Capital sales agent. Customer confirmed:
            - Amount: ₹{loan_amt:,} ({loan_amt//100000} lakhs)
            - Tenure: {loan_tenure_years} years
            
            CRITICAL INSTRUCTIONS:
            1. DO NOT ask for confirmation again - they already confirmed!
            2. DO NOT extract words like 'personal', 'hi', etc. as names
            3. Simply acknowledge and ask for their FULL NAME and MOBILE NUMBER
            
            Example: "Perfect! To proceed with your ₹{loan_amt//100000} lakh loan for {loan_tenure_years} years, please provide your full name and mobile number."
            
            Keep it under 25 words. Be direct and professional."""
            
            response = ai_agent.chat(user_input, system_prompt, max_tokens=150, temperature=0.7)
            return response, None
        
        # Still missing something - ask for it
        # IMPROVED: Be more specific about what's missing
        if current_amount and not current_tenure:
            # We have amount, need tenure
            amt_lakhs = current_amount // 100000
            
            print(f"[NEED] Have amount (₹{amt_lakhs}L), need tenure")
            
            system_prompt = f"""You are a Tata Capital sales agent. 
            The customer has confirmed ₹{current_amount:,} ({amt_lakhs} lakhs) loan amount.
            
            IMPORTANT: Acknowledge this amount positively, then ask for the repayment tenure in years.
            Example: "Excellent! For this ₹{amt_lakhs} lakh loan, how many years would you like to repay it over?"
            Keep it under 25 words. Be positive."""
            
        elif current_tenure and not current_amount:
            # We have tenure, need amount
            tenure_years = current_tenure // 12
            
            print(f"[NEED] Have tenure ({tenure_years} years), need amount")
            
            system_prompt = f"""You are a Tata Capital sales agent.
            The customer has confirmed a {tenure_years}-year repayment tenure.
            
            IMPORTANT: Acknowledge this tenure positively, then ask for the loan amount in lakhs.
            Example: "Great! For this {tenure_years}-year loan, how much would you like to borrow (in lakhs)?"
            Keep it under 22 words. Be positive."""
            
        else:
            # Need both
            print(f"[NEED] Need both amount and tenure")
            
            system_prompt = """You are a Tata Capital sales agent helping with personal loans.
            
            Ask the customer for BOTH the loan amount (in lakhs) and tenure (in years) warmly.
            Example: "I'd love to help! How much would you like to borrow (in lakhs) and for how many years?"
            Keep it under 28 words. Be encouraging."""
        
        response = ai_agent.chat(user_input, system_prompt, max_tokens=150, temperature=0.7)
        return response, None
    
    def _verification_agent(self, user_input):
        """Verify customer identity and email - AI-powered with extraction"""
        
        # CHECK 1: Do we have NAME and PHONE verified?
        has_verified_customer = self.session["data"].get("customer_info") is not None
        
        if not has_verified_customer:
            # Logic to verify Name and Phone (SAME AS BEFORE)
            name = self._extract_name(user_input)
            phone = self._extract_phone(user_input)
            
            # CONTEXT-AWARE: If user provides just 10 digits and we need phone, treat as phone
            has_name = self.session["data"]["name"]
            has_phone = self.session["data"]["phone"]
            
            if not phone and has_name and not has_phone:
                # Check if input is just a 10-digit number
                digit_match = re.search(r'^\s*(\d{10})\s*$', user_input.strip())
                if digit_match:
                    phone = digit_match.group(1)
                    print(f"[CONTEXT] Interpreted '{phone}' as phone number")
            
            if name:
                self.session["data"]["name"] = name
            if phone:
                self.session["data"]["phone"] = phone
            
            # If we have both, verify against database
            if self.session["data"]["name"] and self.session["data"]["phone"]:
                customer = get_customer_by_mobile(self.session["data"]["phone"])
                
                if customer:
                    # CRITICAL: Verify name matches database
                    provided_name = self.session["data"]["name"]
                    database_name = customer["name"]
                    
                    # Normalize names for comparison
                    provided_name_normalized = " ".join(provided_name.lower().split())
                    database_name_normalized = " ".join(database_name.lower().split())
                    
                    # Check if names match (fuzzy match)
                    names_match = (
                        provided_name_normalized in database_name_normalized or 
                        database_name_normalized in provided_name_normalized
                    )
                    
                    if not names_match:
                        # DEV MODE Override
                        if os.getenv("DEV_MODE") == "True":
                            print(f"[DEV MODE] Ignoring name mismatch '{provided_name}' vs '{database_name}'")
                            # We trust the provided name in Dev Mode for the demo flow
                            customer["name"] = provided_name 
                        else:
                            # Name doesn't match database - possible fraud
                            system_prompt = f"""You are a Tata Capital verification agent. 
                            The customer provided name '{provided_name}' but our records show '{database_name}' for this mobile number.
                            
                            IMPORTANT: Politely inform them of the mismatch and ask for the correct registered name.
                            DO NOT ask for DOB, address, or any other fields. ONLY ask for the correct name.
                            Keep it under 30 words."""
                            
                            response = ai_agent.chat(user_input, system_prompt, max_tokens=150, temperature=0.6)
                            return response, None
                    
                    # Name and phone both match - MARK VERIFIED
                    self.session["data"]["customer_info"] = customer
                    print(f"[VERIFIED] Customer identity verified: {customer['name']}")
                    
                    # NOW ASK FOR EMAIL
                    system_prompt = f"""You are a Tata Capital verification agent.
                    You've successfully verified the customer '{customer['name']}'.
                    
                    IMPORTANT: 
                    1. Acknowledge the verification.
                    2. Now ask for their EMAIL ADDRESS to send a verification OTP.
                    
                    Example: "Thank you, {customer['name']}! Your details are verified. Can you please share your email address so I can send you a verification OTP?"
                    
                    Keep response under 30 words."""
                    
                    response = ai_agent.chat(user_input, system_prompt, max_tokens=120, temperature=0.6)
                    return response, None
                else:
                    # Phone not found - DEV MODE CHECK
                    if os.getenv("DEV_MODE") == "True":
                        provided_name = self.session["data"]["name"]
                        print(f"[DEV MODE] Auto-registering guest: {provided_name} ({self.session['data']['phone']})")
                        
                        # Create guest customer
                        customer = {
                            "name": provided_name,
                            "phone": self.session["data"]["phone"],
                            "pre_approved_limit": 800000,
                            "is_guest": True
                        }
                        
                        self.session["data"]["customer_info"] = customer
                        print(f"[VERIFIED] Guest identity verified: {provided_name}")
                        
                        # NOW ASK FOR EMAIL (Same as success path)
                        system_prompt = f"""You are a Tata Capital verification agent.
                        You've registered a new guest user '{customer['name']}'.
                        
                        IMPORTANT: 
                        1. Welcome them as a new customer.
                        2. Ask for their EMAIL ADDRESS to send a verification OTP.
                        
                        Example: "Welcome to Tata Capital, {customer['name']}! I've registered your details. To proceed, please share your email address for OTP verification."
                        
                        Keep response under 30 words."""
                        
                        response = ai_agent.chat(user_input, system_prompt, max_tokens=120, temperature=0.6)
                        return response, None

                    # AI-powered error message - Customer not found
                    system_prompt = """You are a Tata Capital verification agent. 
                    The mobile number is not found in our system.
                    
                    IMPORTANT: Politely ask for the correct registered mobile number.
                    DO NOT ask for DOB, email, or any other fields. ONLY ask for the mobile number.
                    Keep it under 25 words."""
                    
                    response = ai_agent.chat(user_input, system_prompt, max_tokens=120, temperature=0.6)
                    return response, None
            
            # Ask for missing information with AI - with acknowledgment
            if has_name and not has_phone:
                system_prompt = f"""You are a Tata Capital verification agent.
                The customer's name is {has_name}.
                
                IMPORTANT: Acknowledge their name, then ask ONLY for their 10-digit mobile number.
                DO NOT ask for DOB, email, PAN, or any other information.
                Example: "Thank you, {has_name}! Could you please provide your registered mobile number?"
                Keep response under 20 words."""
            elif has_phone and not has_name:
                system_prompt = f"""You are a Tata Capital verification agent.
                The customer's phone is {has_phone}.
                
                IMPORTANT: Acknowledge the phone, then ask ONLY for their full name as registered.
                DO NOT ask for DOB, email, or any other information.
                Example: "Got it! Could you please provide your full name as registered with us?"
                Keep response under 20 words."""
            else:
                system_prompt = """You are a Tata Capital verification agent.
                
                IMPORTANT: Ask ONLY for the customer's full name AND mobile number to verify their identity.
                DO NOT ask for DOB, email, PAN, address, or any other information. We only need name and phone.
                Example: "To verify your details, may I have your full name and mobile number?"
                Keep response under 20 words."""
            
            response = ai_agent.chat(user_input, system_prompt, max_tokens=120, temperature=0.6)
            return response, None
        
        # --------------------------------------------------------------------------------
        # CHECK 2: Identity is verified. Now handle EMAIL and OTP
        # --------------------------------------------------------------------------------
        email_verified = self.session["data"].get("otp_verified", False)
        
        if email_verified:
            # Already verified - shouldn't really stand here, move to underwriting
            self.session["stage"] = "underwriting"
            return self._underwriting_agent(user_input)
        
        # Check if we have an OTP pending
        current_otp = self.session["data"].get("otp")
        
        if current_otp:
            # We are waiting for OTP input
            # Check if user input is 6 digits
            otp_match = re.search(r'(\d{6})', user_input)
            
            if otp_match:
                entered_otp = otp_match.group(1)
                
                if entered_otp == current_otp:
                    # SUCCESS!
                    self.session["data"]["otp_verified"] = True
                    print(f"[OTP SUCCESS] Entered: {entered_otp} matched")
                    
                    self.session["stage"] = "kyc"
                    
                    system_prompt = """You are a Tata Capital agent.
                    Customer successfully verified OTP.
                    
                    IMPORTANT: 
                    1. Confirm the email verification was successful.
                    2. Say you will now proceed to KYC verification.
                    
                    Example: "Email verified! Now we need to complete a quick KYC process."
                    """
                    
                    response = ai_agent.chat(user_input, system_prompt, max_tokens=100, temperature=0.6)
                    
                    # Chain to KYC agent
                    kyc_response, action = self._kyc_agent(user_input)
                    combined_response = f"{response}\n\n{kyc_response}"
                    return combined_response, action
                    
                else:
                    # Wrong OTP
                    print(f"[OTP FAIL] Entered: {entered_otp} != Actual: {current_otp}")
                    return "That OTP appears to be incorrect. Please check your email and try entering the 6-digit code again.", None
            else:
                return "Please enter the valid 6-digit OTP sent to your email address.", None
        
        # No OTP yet - User needs to provide email
        extracted_email = self._extract_email(user_input)
        
        if extracted_email:
            self.session["data"]["email"] = extracted_email
            
            # Generate OTP
            otp_code = str(random.randint(100000, 999999))
            self.session["data"]["otp"] = otp_code
            
            print(f"[OTP GENERATED] {otp_code} for {extracted_email}")
            
            # Send Email
            email_sent = self._send_otp_email(extracted_email, otp_code)
            
            if email_sent:
                return f"I've sent a 6-digit verification code to {extracted_email}. Please enter it here to proceed.", None
            else:
                return f"I tried to send an OTP to {extracted_email} but failed. (Check server console/logs). The code is {otp_code} (Dev Mode). Please enter it.", None
        
        # No email found in input, ask for it
        return "Please provide your valid email address so I can send you a verification OTP.", None

    def _underwriting_agent(self, user_input):
        """Credit check and loan decision"""
        customer = self.session["data"]["customer_info"]
        loan_amount = self.session["data"]["loan_amount"]
        phone = self.session["data"]["phone"]
        
        # Get credit score
        credit_score = get_credit_score(phone)
        self.session["data"]["credit_score"] = credit_score
        
        pre_approved_limit = customer["pre_approved_limit"]
        
        # Decision Logic
        # Rule 1: Credit Score < 700 OR Request > 2x Limit → REJECT
        if credit_score < 700 or loan_amount > (2 * pre_approved_limit):
            self.session["data"]["decision"] = "rejected"
            self.session["stage"] = "closing"
            
            max_with_slip = pre_approved_limit * 2
            
            if credit_score < 700:
                # Rejected due to low credit score
                reason = f"your credit score ({credit_score}) is below our minimum requirement of 700"
                
                # AI-powered helpful response
                system_prompt = f"""You are a Tata Capital loan officer.
                Customer requested: ₹{loan_amount:,}
                Credit Score: {credit_score} (BELOW 700 threshold)
                Pre-approved Limit: ₹{pre_approved_limit:,}
                
                IMPORTANT:
                1. Politely explain the rejection is due to credit score below 700
                2. Tell them their MAXIMUM eligible loan (if credit was good): ₹{pre_approved_limit:,} instantly, or up to ₹{max_with_slip:,} with salary slip
                3. Encourage them to improve credit score and reapply
                
                Example: "I'm sorry, but we cannot approve ₹{loan_amount//100000} lakhs because your credit score ({credit_score}) is below our minimum of 700. Once your score improves, you'd be eligible for up to ₹{pre_approved_limit//100000} lakhs (instant) or ₹{max_with_slip//100000} lakhs (with salary slip). We encourage you to work on improving your credit and reapply!"
                
                Keep it under 50 words. Be empathetic and helpful."""
                
                response = ai_agent.chat(user_input, system_prompt, max_tokens=200, temperature=0.7)
                return response, None
            else:
                # Rejected due to exceeding 2x limit
                max_possible = pre_approved_limit * 2
                
                # AI-powered helpful response
                system_prompt = f"""You are a Tata Capital loan officer.
                Customer requested: ₹{loan_amount:,} ({loan_amount//100000} lakhs)
                Pre-approved Limit: ₹{pre_approved_limit:,} ({pre_approved_limit//100000} lakhs)
                Maximum Possible: ₹{max_possible:,} ({max_possible//100000} lakhs)
                
                IMPORTANT:
                1. Politely explain the requested amount exceeds lending limits
                2. Tell them their MAXIMUM eligible: ₹{pre_approved_limit:,} (instant) or ₹{max_possible:,} (with salary slip)
                3. Suggest they apply for the maximum amount instead
                
                Example: "I'm sorry, but ₹{loan_amount//100000} lakhs exceeds our lending limit for your profile. Your maximum eligible amount is ₹{pre_approved_limit//100000} lakhs (instant approval) or up to ₹{max_possible//100000} lakhs with a salary slip. Would you like to proceed with ₹{max_possible//100000} lakhs instead?"
                
                Keep it under 50 words. Be helpful and offer alternatives."""
                
                response = ai_agent.chat(user_input, system_prompt, max_tokens=200, temperature=0.7)
                return response, None
        
        # Rule 2: Request ≤ Limit → APPROVE
        elif loan_amount <= pre_approved_limit:
            self.session["data"]["decision"] = "approved"
            self.session["stage"] = "closing"
            response = f"Congratulations! Your loan of Rs. {loan_amount:,} has been approved! Your credit score is {credit_score} and you're within your pre-approved limit of Rs. {pre_approved_limit:,}. I'll now generate your sanction letter."
            return response, "generate_sanction"
        
        # Rule 3: Request > Limit but ≤ 2x Limit → Ask for Salary Slip
        else:
            if not self.session["data"]["salary_slip_uploaded"]:
                response = f"Your requested amount (Rs. {loan_amount:,}) is above your pre-approved limit (Rs. {pre_approved_limit:,}), but we can still process this. I'll need you to upload your latest salary slip for verification. Please click the upload button below."
                return response, "upload"
            else:
                # Check if verification passed
                verification = self.session["data"].get("salary_verification")
                
                if verification and not verification.get("eligibility", {}).get("eligible", False):
                    # Salary verification failed eligibility check
                    self.session["data"]["decision"] = "rejected"
                    self.session["stage"] = "closing"
                    
                    reason = verification["eligibility"].get("reason", "salary requirements not met")
                    salary = verification.get("salary_details", {}).get("net_salary", 0)
                    
                    # Calculate maximum they can afford (50% of salary for EMI)
                    max_emi = salary * 0.5
                    # Rough calculation: EMI = (P * R * (1+R)^N) / ((1+R)^N - 1)
                    # For simplicity, assume 10% interest, 3-5 years
                    # Max loan ≈ EMI * 40-50 (for 3-5 year loans)
                    estimated_max_loan = int(max_emi * 45)  # Conservative estimate
                    
                    # AI-powered helpful response
                    system_prompt = f"""You are a Tata Capital loan officer.
                    Customer requested: ₹{loan_amount:,}
                    Salary: ₹{salary:,}/month
                    Rejection reason: {reason}
                    Estimated maximum they can afford: ₹{estimated_max_loan:,} (approx)
                    Pre-approved limit: ₹{pre_approved_limit:,}
                    
                    IMPORTANT:
                    1. Politely explain salary verification failed
                    2. Tell them the specific reason: {reason}
                    3. Suggest a smaller amount they might qualify for (around ₹{estimated_max_loan:,})
                    4. Alternatively, suggest their pre-approved limit (₹{pre_approved_limit:,}) which doesn't need salary verification
                    
                    Example: "Thank you for uploading your salary slip. Unfortunately, {reason}. However, you can apply for your pre-approved amount of ₹{pre_approved_limit//100000} lakhs (instant approval) or consider a smaller loan of around ₹{estimated_max_loan//100000} lakhs that better fits your monthly income."
                    
                    Keep it under 50 words. Be empathetic and offer alternatives."""
                    
                    response = ai_agent.chat(user_input, system_prompt, max_tokens=200, temperature=0.7)
                    return response, None
                
                # Salary slip uploaded and verified successfully, approve the loan
                self.session["data"]["decision"] = "approved"
                self.session["stage"] = "closing"
                
                # Include verification details in response
                monthly_salary = verification.get("extracted_details", {}).get("monthly_salary", 0) if verification else 0
                salary_msg = f" (verified monthly salary: Rs. {monthly_salary:,})" if monthly_salary else ""
                
                response = f"Thank you for uploading your salary slip! After verification{salary_msg}, I'm happy to inform you that your loan of Rs. {loan_amount:,} has been approved! I'll now generate your sanction letter."
                return response, "generate_sanction"
    
    def _closing_agent(self, user_input):
        """Final stage - provide sanction letter or handle post-decision queries"""
        decision = self.session["data"]["decision"]
        
        # FEATURE 1: Check if user wants to check for ANOTHER person
        # Look for patterns like "another name", "different person", "check for [name]"
        new_customer_indicators = ['another name', 'different person', 'check for', 'new customer',
                                   'someone else', 'different name', 'other customer']
        is_new_customer_query = any(indicator in user_input.lower() for indicator in new_customer_indicators)
        
        # Also check if a different name is mentioned
        extracted_name = self._extract_name(user_input)
        current_name = self.session["data"].get("name")
        is_different_name = extracted_name and current_name and extracted_name.lower() != current_name.lower()
        
        if is_new_customer_query or is_different_name:
            print(f"[NEW CUSTOMER] User wants to check for a different person")
            
            # Reset session to start fresh
            self.session["stage"] = "greeting"
            self.session["data"] = {
                "loan_amount": None,
                "tenure": None,
                "name": None,
                "phone": None,
                "email": None,
                "otp": None,
                "otp_verified": None,
                "customer_info": None,
                "credit_score": None,
                "decision": None,
                "salary_slip_uploaded": False,
                "salary_verification": None,
                "sanction_letter": None
            }
            
            # If name was mentioned, extract it for the new query
            extracted_phone = self._extract_phone(user_input)
            
            if extracted_name:
                self.session["data"]["name"] = extracted_name
                print(f"[NEW CUSTOMER] Starting fresh inquiry for: {extracted_name}")
            if extracted_phone:
                self.session["data"]["phone"] = extracted_phone
                print(f"[NEW CUSTOMER] Extracted phone: {extracted_phone}")
            
            # SMART: If we have both name AND phone, skip to negotiation!
            if extracted_name and extracted_phone:
                self.session["stage"] = "negotiation"
                print(f"[NEW CUSTOMER] Have both name and phone, moving to negotiation")
                
                # AI-powered response to ask for loan details
                system_prompt = f"""You are a Tata Capital loan assistant.
                Customer: {extracted_name}
                
                Ask how you can help them with a loan.
                """
                response = ai_agent.chat(user_input, system_prompt, max_tokens=100, temperature=0.7)
                return response, None
            
            return "I've reset the session. How can I help the new customer?", None
            
        if decision == "approved":
            return "Your loan is approved! You can download your sanction letter using the button above. Is there anything else I can help you with?", None
        else:
            return "Is there anything else I can help you with regarding our other loan products?", None

    def set_sanction_letter(self, filename):
        """Store the generated sanction letter filename"""
        self.session["data"]["sanction_letter"] = filename

    def _extract_name(self, text):
        """Extract potential name from text using patterns"""
        # Exclude common non-name words that might look like names
        exclude = ['hi', 'hello', 'hey', 'loan', 'personal', 'tata', 'capital', 'thanks', 'thank', 'you', 'myself', 'name', 'is', 'i', 'am', 'want', 'need']
        
        # Look for "my name is [Name]"
        match = re.search(r'my name is\s+([A-Za-z\s]+)', text, re.IGNORECASE)
        if match:
             name = match.group(1).strip()
             if name.lower() not in exclude:
                 return name
        
        # Look for "I am [Name]" or "Im [Name]" or "I'm [Name]"
        match = re.search(r'i[\'\s]?m\s+([A-Za-z\s]+)', text, re.IGNORECASE)
        if match:
             name = match.group(1).strip()
             if name.lower() not in exclude:
                 return name
        
        # Look for just a name (2-3 words, capitalized) - risky but useful
        # Only if text represents a "statement" of name
        words = text.strip().split()
        
        # Ensure regex checks only alphabetic starts if token is alpha
        # And ensure the candidate actually has letters!
        # "5, 5" -> words=["5,", "5"]. Both have 0.isalpha()=False.
        
        # Check if words are purely numeric or symbols - reject
        if all(not w[0].isalpha() for w in words if len(w) > 0):
             return None
             
        if 2 <= len(words) <= 3 and all(w[0].isupper() for w in words if w[0].isalpha()):
            candidate = " ".join(words)
            # Extra check: must contain at least some letters
            if not any(c.isalpha() for c in candidate):
                return None
                
            if candidate.lower() not in exclude:
                return candidate
                
        return None

    def _extract_phone(self, text):
        """Extract 10-digit mobile number"""
        match = re.search(r'\b[6-9]\d{9}\b', text)
        if match:
            return match.group(0)
        return None

    def _extract_amount(self, text):
        """Extract loan amount from text"""
        text = text.lower().replace(',', '')
        
        # Pattern 1: "5 lakhs", "5.5 lakh", "10l"
        match = re.search(r'(\d+\.?\d*)\s*(lakh|lakhs|l|lac|lacs)', text)
        if match:
            val = float(match.group(1))
            return int(val * 100000)
            
        # Pattern 2: "500000", "5,00,000"
        # Look for large numbers > 10000
        numbers = re.findall(r'\b\d{4,}\b', text)
        if numbers:
            # Return the largest valid looking amount
            for num in numbers:
                val = int(num)
                if 10000 <= val <= 10000000: # 10k to 1cr
                    return val
                    
        return None

    def _extract_tenure(self, text):
        """Extract tenure in months"""
        text = text.lower()
        
        # Pattern 1: "5 years", "2.5 year", "12 months"
        # Check years first
        year_match = re.search(r'(\d+\.?\d*)\s*(year|years|yr|yrs)', text)
        if year_match:
            years = float(year_match.group(1))
            return int(years * 12)
            
        # Check months
        month_match = re.search(r'(\d+)\s*(month|months|mo|mos)', text)
        if month_match:
            return int(month_match.group(1))
            
        return None

    def _extract_email(self, text):
        """Extract email address from text"""
        email_regex = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        match = re.search(email_regex, text)
        if match:
            return match.group(0)
        return None

    def _send_otp_email(self, recipient_email, otp_code):
        """Send OTP to the recipient email using smtplib"""
        sender_email = os.getenv("EMAIL_USER")
        sender_password = os.getenv("EMAIL_PASS")

        if not sender_email or not sender_password:
            print("[ERROR] Email credentials not set in .env (EMAIL_USER, EMAIL_PASS)")
            return False

        try:
            msg = EmailMessage()
            msg.set_content(f"Your Tata Capital Verification OTP is: {otp_code}\n\nThis code is valid for 10 minutes.")
            msg['Subject'] = 'Tata Capital Verification OTP'
            msg['From'] = sender_email
            msg['To'] = recipient_email

            # Connect to Gmail SMTP server
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login(sender_email, sender_password)
                smtp.send_message(msg)
            
            print(f"[EMAIL SENT] OTP sent to {recipient_email}")
            return True
        except Exception as e:
            print(f"[EMAIL ERROR] Failed to send email: {e}")
            return False
