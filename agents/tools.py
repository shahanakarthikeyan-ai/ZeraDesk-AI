"""
Tool implementations for TeleAssist's specialized agents.

Per the paper's Methodology section, these are implemented as mock tools
returning simulated data (see "Limitations: Mock Tools" -- production
deployment would call real telecom OSS/BSS systems through secure APIs).
Each function signature and return shape is designed to be a drop-in
replacement point for real API integrations later.
"""
import random
import uuid
from datetime import datetime, timedelta

# ---------------------------------------------------------------- Billing

def get_balance(session_id: str) -> dict:
    balance = round(random.uniform(15, 480), 2)
    return {"balance_inr": balance, "as_of": datetime.utcnow().isoformat()}


def get_plan_details(session_id: str) -> dict:
    plans = [
        {"name": "Value 179", "validity_days": 24, "data_per_day_gb": 1.0, "voice": "Unlimited"},
        {"name": "Popular 239", "validity_days": 28, "data_per_day_gb": 1.5, "voice": "Unlimited"},
        {"name": "Power 599", "validity_days": 56, "data_per_day_gb": 2.0, "voice": "Unlimited"},
        {"name": "Max 999", "validity_days": 84, "data_per_day_gb": 2.0, "voice": "Unlimited"},
    ]
    plan = random.choice(plans)
    remaining_days = random.randint(1, plan["validity_days"])
    return {**plan, "remaining_validity_days": remaining_days,
            "remaining_data_gb": round(random.uniform(0.1, plan["data_per_day_gb"] * remaining_days), 2)}


def process_refund(session_id: str, amount: float | None = None) -> dict:
    refund_id = "RFD-" + uuid.uuid4().hex[:8].upper()
    amount = amount or round(random.uniform(10, 300), 2)
    eta = (datetime.utcnow() + timedelta(days=random.choice([3, 4, 5]))).strftime("%Y-%m-%d")
    return {"refund_id": refund_id, "amount_inr": amount, "status": "initiated", "expected_by": eta}


def update_plan(session_id: str, new_plan: str | None = None) -> dict:
    new_plan = new_plan or "Popular 239"
    return {"status": "success", "new_plan": new_plan,
            "effective_from": datetime.utcnow().strftime("%Y-%m-%d"),
            "confirmation_id": "PLN-" + uuid.uuid4().hex[:8].upper()}


# --------------------------------------------------------------- Technical

def run_diagnostic(session_id: str) -> dict:
    outcomes = [
        {"issue": "tower_outage", "detail": "Scheduled maintenance detected on nearest tower.", "eta_hours": random.choice([2, 4, 6])},
        {"issue": "sim_provisioning", "detail": "SIM profile requires re-provisioning on the network.", "eta_hours": 1},
        {"issue": "device_configuration", "detail": "APN / network settings appear misconfigured on the device.", "eta_hours": 0},
        {"issue": "no_issue_found", "detail": "Network parameters look normal on our end.", "eta_hours": 0},
    ]
    return random.choice(outcomes)


def create_ticket_tool(session_id: str, category: str, priority: str, reason: str, query: str, context: str = "",
                        sentiment_label: str | None = None, sentiment_score: float | None = None) -> dict:
    from database.db import create_ticket
    ticket_id = create_ticket(session_id, category, priority, reason, query, context,
                               sentiment_label, sentiment_score)
    return {"ticket_id": ticket_id, "status": "open", "priority": priority}


# ----------------------------------------------------------------- Account

def verify_identity(session_id: str, otp: str | None = None) -> dict:
    # Simulated OTP verification -- always succeeds in this demo environment.
    return {"verified": True, "method": "OTP", "verified_at": datetime.utcnow().isoformat()}


def get_account_details(session_id: str) -> dict:
    return {
        "customer_id": "CUS-" + uuid.uuid4().hex[:6].upper(),
        "connection_type": random.choice(["Prepaid", "Postpaid"]),
        "activation_date": (datetime.utcnow() - timedelta(days=random.randint(30, 2000))).strftime("%Y-%m-%d"),
        "kyc_status": "Verified",
    }


def process_sim_request(session_id: str, request_type: str = "replacement") -> dict:
    return {"request_type": request_type, "status": "processing",
            "reference_id": "SIM-" + uuid.uuid4().hex[:8].upper(),
            "expected_completion_hours": 24}


def initiate_porting(session_id: str) -> dict:
    upc = "".join(random.choices("0123456789", k=8))
    return {"upc": upc, "status": "initiated",
            "expected_completion_days": random.choice([3, 5, 7])}
