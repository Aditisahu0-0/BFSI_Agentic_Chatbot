# Tata Capital AI Chatbot

A full-stack AI-powered sales assistant for Tata Capital personal loans, featuring multi-agent orchestration, intelligent conversation flow, and automated loan processing.

## 🚀 Features

- **Multi-Agent Orchestration**: Intelligent routing through greeting, negotiation, verification, underwriting, and closing stages
- **Smart Credit Decisioning**: 
  - Automatic approval for loans within pre-approved limits
  - Credit score validation (minimum 700)
  - Salary slip upload for higher loan amounts
- **PDF Generation**: Automated sanction letter creation
- **Modern UI**: React frontend with dark mode support and Tata Capital branding
- **Real-time Chat**: Natural conversation flow powered by OpenAI GPT-3.5

## 📋 Prerequisites

- **Python 3.8+** (for backend)
- **Node.js 18+** (for frontend)
- **OpenAI API Key** (already configured in `.env`)

## 🛠️ Installation & Setup

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the backend server
uvicorn main:app --reload
```

Backend will run at `http://localhost:8000`

### Frontend Setup

```bash
# Navigate to frontend directory (in a new terminal)
cd frontend

# Install dependencies
npm install

# Run the development server
npm run dev
```

Frontend will run at `http://localhost:5173`

## 💳 Test Credentials

Use these mock customer details to test the system:

| Name | Mobile | Pre-approved Limit | Credit Score | Result |
|------|--------|-------------------|--------------|--------|
| Rajesh Kumar | 9876543210 | ₹5,00,000 | 780 | ✅ Auto-approve |
| Priya Sharma | 9876543211 | ₹3,00,000 | 650 | ❌ Reject (low score) |
| Amit Patel | 9876543212 | ₹7,50,000 | 820 | ✅ Auto-approve |
| Sneha Reddy | 9876543213 | ₹4,00,000 | 690 | ❌ Reject (low score) |
| Vikram Singh | 9876543214 | ₹6,00,000 | 750 | ✅ Auto-approve |

## 🎯 Testing the Flow

### Scenario 1: Instant Approval (Within Limit)
```
User: "Hi"
Agent: [Greeting]
User: "I need a loan of 3 lakhs for 36 months"
Agent: [Confirms details]
User: "Rajesh Kumar 9876543210"
Agent: [Approves and generates sanction letter] ✅
```

### Scenario 2: Rejection (Low Credit Score)
```
User: "Hi"
Agent: [Greeting]
User: "I need 2 lakhs for 24 months"
Agent: [Confirms details]
User: "Priya Sharma 9876543211"
Agent: [Rejects due to credit score < 700] ❌
```

### Scenario 3: Salary Slip Required (Above Limit)
```
User: "Hi"
Agent: [Greeting]
User: "I need 10 lakhs for 48 months"
Agent: [Confirms details]
User: "Rajesh Kumar 9876543210"
Agent: [Requests salary slip upload] 📄
[Upload file via button]
Agent: [Approves after verification] ✅
```

## 🏗️ Project Structure

```
tata-capital-chatbot/
├── backend/
│   ├── main.py              # FastAPI app & endpoints
│   ├── agents.py            # Multi-agent orchestration
│   ├── mock_data.py         # Customer & credit score data
│   ├── pdf_service.py       # Sanction letter generation
│   ├── requirements.txt     # Python dependencies
│   ├── .env                 # OpenAI API key
│   └── uploads/             # Generated files
│       ├── sanction_letters/
│       └── salary_slips/
└── frontend/
    ├── src/
    │   ├── App.jsx          # Main app component
    │   ├── main.jsx         # Entry point
    │   ├── index.css        # Global styles
    │   └── components/
    │       └── ChatInterface.jsx  # Chat UI
    ├── index.html
    ├── package.json
    ├── tailwind.config.js   # Tata Capital theme
    └── vite.config.js
```

## 🎨 UI Features

- **Theme Toggle**: Switch between light and dark modes
- **Stage Indicator**: Visual feedback on conversation progress
- **Typing Indicator**: Animated dots while AI is responding
- **File Upload**: Drag-and-drop salary slip upload
- **PDF Download**: One-click sanction letter download
- **Responsive Design**: Works on desktop and mobile

## 🔧 API Endpoints

### `POST /chat`
Handle conversation with AI agent
```json
{
  "user_message": "I need a loan",
  "session_id": "session_123"
}
```

### `POST /upload`
Upload salary slip document
```
Content-Type: multipart/form-data
file: [PDF/Image file]
session_id: "session_123"
```

### `GET /download/{filename}`
Download generated sanction letter PDF

## 🤖 Agent Logic

1. **Greeting Agent**: Welcome message
2. **Sales Agent**: Collects loan amount & tenure
3. **Verification Agent**: Validates customer identity
4. **Underwriting Agent**: Credit check & decision
   - Score < 700 → REJECT
   - Amount > 2x Limit → REJECT
   - Amount ≤ Limit → APPROVE
   - Limit < Amount ≤ 2x Limit → Request salary slip
5. **Closing Agent**: Delivers final decision

## 📝 Notes

- All sessions are stored in-memory (resets on server restart)
- OpenAI API key is securely stored in `.env` file
- Mock data is used for demonstration purposes
- PDF generation uses FPDF library

## 🎉 Success Criteria

✅ Natural conversation flow from "Hi" to "Loan Sanctioned"  
✅ Multi-agent orchestration working correctly  
✅ Credit decisioning rules implemented  
✅ File upload functionality  
✅ PDF generation and download  
✅ Theme toggle (Light/Dark mode)  
✅ Professional Tata Capital UI

## 🚧 Future Enhancements

- Database integration (replace mock data)
- User authentication
- Email notifications
- SMS verification
- Document OCR for salary slip verification
- Analytics dashboard

---

Built with ❤️ for Tata Capital
