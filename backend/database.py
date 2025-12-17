import sqlite3
import json
import os
from datetime import datetime

DB_PATH = "tata_capital.db"

def init_db():
    """Initialize the database with required tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create KYC Records table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS kyc_records (
        session_id TEXT PRIMARY KEY,
        phone TEXT,
        pan_data TEXT,  -- JSON stored as text
        aadhaar_data TEXT, -- JSON stored as text
        video_verified INTEGER, -- Boolean 0/1
        created_at TEXT
    )
    ''')
    
    conn.commit()
    conn.close()
    print("[DB] Database initialized")

def save_kyc_record(session_id, phone, pan_data=None, aadhaar_data=None, video_verified=False):
    """Save or update KYC record"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if record exists
    cursor.execute("SELECT * FROM kyc_records WHERE session_id=?", (session_id,))
    exists = cursor.fetchone()
    
    now = datetime.now().isoformat()
    
    # Serialize JSON
    pan_json = json.dumps(pan_data) if pan_data else None
    aadhaar_json = json.dumps(aadhaar_data) if aadhaar_data else None
    
    if exists:
        # Update existing record
        # Only update fields that are provided
        update_fields = []
        params = []
        
        if pan_data:
            update_fields.append("pan_data = ?")
            params.append(pan_json)
        if aadhaar_data:
            update_fields.append("aadhaar_data = ?")
            params.append(aadhaar_json)
        if video_verified is not None:
            update_fields.append("video_verified = ?")
            params.append(1 if video_verified else 0)
        
        if update_fields:
            params.append(session_id)
            query = f"UPDATE kyc_records SET {', '.join(update_fields)} WHERE session_id = ?"
            cursor.execute(query, params)
    else:
        # Insert new record
        cursor.execute(
            "INSERT INTO kyc_records (session_id, phone, pan_data, aadhaar_data, video_verified, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (session_id, phone, pan_json, aadhaar_json, 1 if video_verified else 0, now)
        )
    
    conn.commit()
    conn.close()
    print(f"[DB] KYC record saved for {session_id}")

def get_kyc_record(session_id):
    """Retrieve KYC record"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM kyc_records WHERE session_id=?", (session_id,))
    row = cursor.fetchone()
    
    conn.close()
    
    if row:
        return {
            "session_id": row["session_id"],
            "phone": row["phone"],
            "pan_data": json.loads(row["pan_data"]) if row["pan_data"] else None,
            "aadhaar_data": json.loads(row["aadhaar_data"]) if row["aadhaar_data"] else None,
            "video_verified": bool(row["video_verified"]),
            "created_at": row["created_at"]
        }
    return None

# Initialize on module load
init_db()
