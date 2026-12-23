"""
Zera Desk AI (TeleAssist) -- Flask web application entry point.

Run with: python run.py
Then open: http://localhost:5000
"""

import uuid
import os

from flask import Flask, request, jsonify, render_template, session

from database.customer_db import (
    init_customer_db,
    register_customer,
    authenticate,
    get_customer,
    update_customer,
    customer_context,
)

from database.db import (
    init_db,
    get_tickets,
    get_conversation,
    get_stats,
)

from agents.graph import run_turn
from agents import llm_client


app = Flask(__name__)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "CHANGE-THIS-SECRET-BEFORE-DEPLOYMENT"
)

# Initialize databases
init_db()
init_customer_db()


@app.route("/")
def index():
    if "session_id" not in session:
        session["session_id"] = "SES-" + uuid.uuid4().hex[:10]

    return render_template(
        "index.html",
        llm_configured=llm_client.is_configured(),
        llm_provider=llm_client.PROVIDER
    )


# ---------------------------------------------------------
# CHAT API
# ---------------------------------------------------------

@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(force=True)

    query = (data.get("message") or "").strip()

    session_id = (
        data.get("session_id")
        or session.get("session_id")
        or "anonymous"
    )

    if not query:
        return jsonify({"error": "Please enter a message."}), 400

    # Get logged-in customer profile
    customer = None

    customer_id = session.get("customer_id")

    if customer_id:
        customer = get_customer(customer_id)

    # Generate personalized response
    result = run_turn(
        session_id,
        query,
        customer_context(customer),
        customer
    )

    retrieval = result.get("retrieval", {})

    return jsonify({
        "response": result.get("response", ""),
        "agent": result.get("agent"),
        "intent": result.get("intent"),
        "language": result.get("language"),

        "sentiment": {
            "label": result.get("sentiment_label"),
            "score": result.get("sentiment_score")
        },

        "escalated": bool(result.get("escalated")),
        "ticket_id": result.get("ticket_id"),
        "priority": result.get("priority"),

        "retrieval_score": retrieval.get("top_score"),

        "sources": [
            {
                "id": item["id"],
                "category": item["category"],
                "score": round(item["score"], 3)
            }
            for item in retrieval.get("results", [])[:3]
        ],

        "llm_generated": llm_client.is_configured()
    })


# ---------------------------------------------------------
# CUSTOMER PORTAL
# ---------------------------------------------------------

@app.route("/customer")
def customer_portal():
    return render_template("customer.html")


# ---------------------------------------------------------
# CUSTOMER REGISTRATION
# ---------------------------------------------------------

@app.route("/api/customer/register", methods=["POST"])
def customer_register():

    data = request.get_json(silent=True) or {}

    required = [
        "full_name",
        "phone",
        "password"
    ]

    if any(
        not str(data.get(key, "")).strip()
        for key in required
    ):
        return jsonify({
            "error": "Name, mobile number and password are required."
        }), 400

    if len(str(data["password"])) < 10:
        return jsonify({
            "error": "Use a password with at least 10 characters."
        }), 400

    try:

        customer_id = register_customer(
            full_name=data["full_name"],
            phone=data["phone"],
            password=data["password"],

            provider=data.get("provider", ""),
            plan_name=data.get("plan_name", ""),
            plan_price=data.get("plan_price") or None,
            validity_date=data.get("validity_date", ""),
            data_allowance_gb=data.get("data_allowance_gb") or None,

            support_notes=data.get("support_notes", ""),
            consent=bool(data.get("consent"))
        )

    except Exception as exc:

        message = (
            "This mobile number may already be registered."
            if "UNIQUE" in str(exc)
            else str(exc)
        )

        return jsonify({"error": message}), 409

    session["customer_id"] = customer_id

    return jsonify({
        "customer": get_customer(customer_id),
        "notice": (
            "Account created. Phone ownership has NOT been "
            "OTP-verified."
        )
    }), 201


# ---------------------------------------------------------
# CUSTOMER LOGIN
# ---------------------------------------------------------

@app.route("/api/customer/login", methods=["POST"])
def customer_login():

    data = request.get_json(silent=True) or {}

    customer = authenticate(
        str(data.get("phone", "")),
        str(data.get("password", ""))
    )

    if not customer:
        return jsonify({
            "error": "Invalid mobile number or password."
        }), 401

    session["customer_id"] = customer["id"]

    return jsonify({
        "customer": customer
    })


# ---------------------------------------------------------
# GET LOGGED-IN CUSTOMER
# ---------------------------------------------------------

@app.route("/api/customer/me", methods=["GET"])
def customer_me():

    customer_id = session.get("customer_id")

    customer = (
        get_customer(customer_id)
        if customer_id
        else None
    )

    if not customer:
        return jsonify({
            "error": "Not signed in."
        }), 401

    return jsonify({
        "customer": customer
    })


# ---------------------------------------------------------
# UPDATE CUSTOMER PROFILE
# ---------------------------------------------------------

@app.route("/api/customer/profile", methods=["PUT"])
def customer_profile_update():

    customer_id = session.get("customer_id")

    if not customer_id:
        return jsonify({
            "error": "Please sign in first."
        }), 401

    data = request.get_json(silent=True) or {}

    updated_customer = update_customer(
        customer_id,
        data
    )

    return jsonify({
        "customer": updated_customer
    })


# ---------------------------------------------------------
# CUSTOMER LOGOUT
# ---------------------------------------------------------

@app.route("/api/customer/logout", methods=["POST"])
def customer_logout():

    session.pop("customer_id", None)

    return jsonify({
        "ok": True
    })


# ---------------------------------------------------------
# SUPPORT TICKETS
# ---------------------------------------------------------

@app.route("/api/tickets", methods=["GET"])
def tickets():

    session_id = request.args.get("session_id")

    return jsonify(
        get_tickets(session_id=session_id)
    )


# ---------------------------------------------------------
# CHAT HISTORY
# ---------------------------------------------------------

@app.route("/api/history", methods=["GET"])
def history():

    session_id = (
        request.args.get("session_id")
        or session.get("session_id")
    )

    return jsonify(
        get_conversation(session_id)
    )


# ---------------------------------------------------------
# DASHBOARD STATISTICS
# ---------------------------------------------------------

@app.route("/api/stats", methods=["GET"])
def stats():

    return jsonify(
        get_stats()
    )


# ---------------------------------------------------------
# SESSION MANAGEMENT
# ---------------------------------------------------------

@app.route("/api/session", methods=["GET"])
def get_session():

    if "session_id" not in session:
        session["session_id"] = (
            "SES-" + uuid.uuid4().hex[:10]
        )

    return jsonify({
        "session_id": session["session_id"]
    })


# ---------------------------------------------------------
# APPLICATION ENTRY POINT
# ---------------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )