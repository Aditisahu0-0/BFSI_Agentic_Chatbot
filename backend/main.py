import shutil
import os
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from agents import AgentOrchestrator, SESSIONS
from salary_verification import SalaryVerificationService
from hybrid_ai import HybridAIAgent
from pdf_service import generate_sanction_letter

# KYC Imports
from vision_service import VisionService
from database import save_kyc_record, get_kyc_record

app = FastAPI(title="Tata Capital AI Chatbot")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Services
ai_agent = HybridAIAgent()
vision_service = VisionService()

# Request/Response models
class ChatRequest(BaseModel):
    user_message: str
    session_id: str

class ChatResponse(BaseModel):
    agent_response: str
    current_stage: str
    action_required: Optional[str] = None
    session_data: Dict[str, Any]

@app.get("/")
def read_root():
    return {
        "message": "Tata Capital AI Chatbot API",
        "version": "1.0.0",
        "endpoints": ["/chat", "/upload", "/download"]
    }

class DevModeRequest(BaseModel):
    enabled: bool

@app.get("/dev-mode")
async def get_dev_mode():
    """Get current status of Dev Mode"""
    is_enabled = os.environ.get("DEV_MODE") == "True"
    return {"dev_mode": is_enabled}

@app.post("/dev-mode")
async def set_dev_mode(request: DevModeRequest):
    """Toggle Dev Mode dynamically"""
    if request.enabled:
        os.environ["DEV_MODE"] = "True"
        print("[INFO] DEV_MODE enabled via API")
    else:
        os.environ["DEV_MODE"] = "False"
        print("[INFO] DEV_MODE disabled via API")
    
    return {"dev_mode": os.environ.get("DEV_MODE") == "True"}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint - handles conversation with the AI agent
    """
    try:
        print(f"[INFO] Received chat request - Session: {request.session_id}")
        print(f"[INFO] User message: {request.user_message}")
        
        # Initialize agent orchestrator for this session
        orchestrator = AgentOrchestrator(request.session_id)
        
        print(f"[INFO] Running agent logic...")
        # Run agent logic
        result = orchestrator.run_agent_logic(request.user_message)
        
        print(f"[INFO] Agent logic completed - Action: {result.get('action_required')}")
        
        # If action is to generate sanction letter, do it now
        if result["action_required"] == "generate_sanction":
            print(f"[INFO] Generating sanction letter...")
            name = result["session_data"]["name"]
            amount = result["session_data"]["loan_amount"]
            tenure = result["session_data"]["tenure"]
            
            # Generate PDF
            filename = generate_sanction_letter(name, amount, tenure=tenure)
            
            # Store filename in session
            orchestrator.set_sanction_letter(filename)
            
            # Update action to download
            result["action_required"] = "download"
            result["session_data"]["sanction_letter"] = filename
            print(f"[INFO] Sanction letter generated: {filename}")
        
        return ChatResponse(**result)
    
    except Exception as e:
        print(f"[ERROR] Chat endpoint failed: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    session_id: str = Form(...),
    doc_type: str = Form("salary_slip") # New parameter with default
):
    """
    Handle checking uploaded files: Salary Slips, KYC Documents (PAN/Aadhaar), Videos
    """
    try:
        orchestrator = AgentOrchestrator(session_id)
        session_data = orchestrator.session["data"]
        
        # Base upload dir
        upload_dir = os.path.join("uploads", doc_type)
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, f"{session_id}_{file.filename}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        print(f"[UPLOAD] Received {doc_type}: {file_path}")

        # ---------------------------------------------------------
        # 1. Salary Slip Verification (Existing)
        # ---------------------------------------------------------
        if doc_type == "salary_slip":
             # Validate file type - only PDF/Image for now
            file_ext = os.path.splitext(file.filename)[1].lower()
            if file_ext not in [".pdf", ".jpg", ".jpeg", ".png"]:
                 raise HTTPException(status_code=400, detail="Invalid file format for salary slip")

            # Get applicant details from chat session
            session_name = session_data.get("name")
            session_phone = session_data.get("phone")
            requested_loan = session_data.get("loan_amount")
            
            if not session_name or not session_phone:
                raise HTTPException(status_code=400, detail="Please provide your name and phone number in the chat first")

            # Initialize verification service
            verification_service = SalaryVerificationService(ai_agent)
            
            # Verify the salary slip
            print(f"[INFO] Starting verification for requested loan: ₹{requested_loan:,}")
            verification_result = verification_service.verify_salary_slip(file_path, requested_loan)
            
            if not verification_result["success"]:
                if os.path.exists(file_path): os.remove(file_path)
                raise HTTPException(status_code=400, detail=verification_result["error"])
            
            # CRITICAL: Verify name from PDF matches name from chat
            pdf_name = verification_result.get("extracted_details", {}).get("name")
            if pdf_name:
                # Normalize names for comparison (remove extra spaces, case insensitive)
                pdf_name_normalized = " ".join(pdf_name.lower().split())
                session_name_normalized = " ".join(session_name.lower().split())
                
                # Check if names match (fuzzy match - check if one contains the other)
                names_match = (
                    pdf_name_normalized in session_name_normalized or 
                    session_name_normalized in pdf_name_normalized
                )
                
                if not names_match:
                    # DEV MODE Override
                    if os.getenv("DEV_MODE") == "True":
                         print(f"[DEV MODE] Ignoring Salary Slip Name Mismatch: Chat='{session_name}' vs PDF='{pdf_name}'")
                    else:
                        # Delete the file - name mismatch
                        if os.path.exists(file_path):
                            os.remove(file_path)
                        
                        raise HTTPException(
                            status_code=400,
                            detail=f"Name mismatch: You provided '{session_name}' in chat, but the salary slip shows '{pdf_name}'. Please upload your own salary slip."
                        )
                
                print(f"[VERIFY] ✓ Name matched: Chat='{session_name}' <-> PDF='{pdf_name}'")
            else:
                print(f"[WARN] Could not extract name from PDF for verification")

            # Handle ineligible applicant
            if not verification_result["eligibility"]["eligible"]:
                # Keep the file but mark as ineligible
                orchestrator.mark_salary_slip_uploaded(verification_result)
                
                return {
                    "message": "Salary slip verified but loan not approved",
                    "filename": file.filename,
                    "verification": {
                        "valid_salary_slip": True,
                        "eligible": False,
                        "monthly_salary": verification_result["extracted_details"]["monthly_salary"],
                        "reason": verification_result["eligibility"]["reason"],
                        "max_eligible_amount": verification_result["eligibility"]["max_loan_amount"]
                    }
                }
            
            # Success - mark as uploaded with verification data
            orchestrator.mark_salary_slip_uploaded(verification_result)
            
            print(f"[SUCCESS] Salary slip verified and approved!")
            
            return {
                "message": "Salary slip verified successfully",
                "filename": file.filename,
                "verification": {
                    "valid_salary_slip": True,
                    "eligible": True,
                    "monthly_salary": verification_result["extracted_details"]["monthly_salary"],
                    "max_eligible_amount": verification_result["eligibility"]["max_loan_amount"],
                    "extracted_details": {
                        "name": verification_result["extracted_details"].get("name"),
                        "company": verification_result["extracted_details"].get("company"),
                        "month": verification_result["extracted_details"].get("month")
                    }
                }
            }

        # ---------------------------------------------------------
        # 2. KYC Document (PAN / Aadhaar)
        # ---------------------------------------------------------
        elif doc_type in ["pan", "aadhaar"]:
            # Use Vision Service to extract details
            print(f"[KYC] Processing {doc_type} with Vision AI...")
            session_name = session_data.get("name")
            extracted_data = vision_service.extract_document_details(file_path, doc_type, expected_name=session_name)
            
            if not extracted_data.get("valid", False):
                os.remove(file_path)
                raise HTTPException(status_code=400, detail=f"Invalid {doc_type.upper()} image. Could not extracting details.")
            
            # Save extracted data to session
            orchestrator.update_kyc_data(doc_type, extracted_data, file_path)
            
            # Save to Database
            save_kyc_record(
                session_id=session_id,
                phone=session_data.get("phone"),
                pan_data=session_data.get("kyc_pan") if doc_type == "pan" else None,
                aadhaar_data=session_data.get("kyc_aadhaar") if doc_type == "aadhaar" else None
            )

            return {
                "message": f"{doc_type.upper()} verified successfully",
                "extracted": extracted_data
            }

        # ---------------------------------------------------------
        # 3. KYC Video (Liveness)
        # ---------------------------------------------------------
        elif doc_type == "video":
            print(f"[KYC] Processing Video (Extracting Frame)...")
            frame_result = vision_service.extract_frame_for_matching(file_path)
            
            if not frame_result["success"]:
                raise HTTPException(status_code=400, detail="Could not process video. Please ensure it is a valid video file.")
            
            # Perform Face Match if we have an ID photo
            pan_path = session_data.get("kyc_pan_path")
            aadhaar_path = session_data.get("kyc_aadhaar_path")
            id_path = pan_path or aadhaar_path
            
            match_result = {"match": True} # Default if no ID to match against (rare)
            
            if id_path and frame_result.get("face_image_path"):
                print(f"[KYC] Matching Face against {id_path}...")
                match_result = vision_service.match_faces(id_path, frame_result["face_image_path"])
            
            if not match_result.get("match"):
                 raise HTTPException(status_code=400, detail="Face mismatch! The person in the video does not match the ID card.")
            
            # Success
            orchestrator.mark_kyc_complete()
            save_kyc_record(session_id=session_id, phone=session_data.get("phone"), video_verified=True)
            
            return {
                "message": "Video verification successful! KYC Complete."
            }
            
        else:
            raise HTTPException(status_code=400, detail="Unknown document type")

    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"[ERROR] Upload endpoint failed: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download/{filename}")
async def download_sanction_letter(filename: str):
    """
    Download generated sanction letter PDF
    """
    try:
        file_path = os.path.join("uploads", "sanction_letters", filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/pdf"
        )
    
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
