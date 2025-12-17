# Mock customer database
CUSTOMERS = [
    {
        "name": "Rajesh Kumar",
        "mobile": "9876543210",
        "date_of_birth": "1985-03-15",
        "pre_approved_limit": 500000,
        "current_loan": 0
    },
    {
        "name": "Priya Sharma",
        "mobile": "9876543211",
        "date_of_birth": "1990-07-22",
        "pre_approved_limit": 300000,
        "current_loan": 50000
    },
    {
        "name": "Amit Patel",
        "mobile": "9876543212",
        "date_of_birth": "1988-11-08",
        "pre_approved_limit": 750000,
        "current_loan": 100000
    },
    {
        "name": "Sneha Reddy",
        "mobile": "9876543213",
        "date_of_birth": "1992-05-30",
        "pre_approved_limit": 400000,
        "current_loan": 0
    },
    {
        "name": "Vikram Singh",
        "mobile": "9876543214",
        "date_of_birth": "1987-09-12",
        "pre_approved_limit": 600000,
        "current_loan": 200000
    },
    {
        "name": "Amit Verma",
        "mobile": "9876543215",
        "date_of_birth": "1991-01-25",
        "pre_approved_limit": 550000,
        "current_loan": 0
    }
]

# Mock credit scores (mobile -> score)
CREDIT_SCORES = {
    "9876543210": 780,  # Good score
    "9876543211": 650,  # Below threshold
    "9876543212": 820,  # Excellent score
    "9876543213": 690,  # Below threshold
    "9876543214": 750,  # Good score
    "9876543215": 790   # Good score - Amit Verma
}

def get_customer_by_mobile(mobile):
    """Find customer by mobile number"""
    for customer in CUSTOMERS:
        if customer["mobile"] == mobile:
            return customer
    return None

def get_credit_score(mobile):
    """Get credit score by mobile number"""
    return CREDIT_SCORES.get(mobile, None)
