"""
ZeraDesk AI - Multi-Agent Customer Support System

Important:
- Uses the customer's saved profile for personalization.
- Does not invent live balance, remaining data or network diagnostics.
- Creates support tickets when a query needs human follow-up.
"""

from typing import TypedDict, Optional, Dict, Any

from langgraph.graph import StateGraph, START, END

from rag.retriever import get_retriever, detect_language
from sentiment.analyzer import analyze as analyze_sentiment, should_escalate
from agents.llm_client import generate_response
from database.db import log_turn, create_ticket


RETRIEVAL_FALLBACK_THRESHOLD = 0.30


class ConversationState(TypedDict, total=False):
    session_id: str
    query: str
    language: str
    sentiment_label: str
    sentiment_score: float
    intent: str
    retrieval: Dict[str, Any]
    tool_result: Optional[Dict[str, Any]]
    response: str
    agent: str
    escalated: bool
    ticket_id: Optional[str]
    priority: Optional[str]
    customer_context: str
    customer_profile: Optional[Dict[str, Any]]


INTENT_KEYWORDS = {
    "Billing": [
        "balance", "recharge", "bill", "plan", "refund",
        "payment", "charge", "invoice", "subscription",
        "price", "data pack", "இருப்பு", "ரீசார்ஜ்",
        "பில்", "திட்டம்", "கட்டணம்", "பணம்"
    ],
    "Technical": [
        "signal", "network", "internet", "speed", "slow",
        "call drop", "calls", "sms", "wifi", "hotspot",
        "5g", "4g", "apn", "no service", "coverage",
        "நெட்வொர்க்", "சிக்னல்", "இணையம்", "வேகம்"
    ],
    "Account": [
        "port", "porting", "sim", "kyc", "esim",
        "aadhaar", "identity", "address", "account",
        "profile", "mobile number", "போர்ட்", "சிம்",
        "கணக்கு", "முகவரி"
    ]
}


COMPLAINT_KEYWORDS = [
    "angry", "furious", "frustrated", "terrible",
    "worst", "unacceptable", "formal complaint",
    "escalate", "not resolved", "nobody helped",
    "புகார்", "கோபம்", "மோசம்"
]


def _score_intent(query):
    query_lower = query.lower()
    scores = {category: 0 for category in INTENT_KEYWORDS}

    for category, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in query_lower or keyword in query:
                scores[category] += 1

    return scores


def supervisor_node(state: ConversationState):

    query = state["query"]
    language = detect_language(query)
    sentiment = analyze_sentiment(query)

    query_lower = query.lower()

    complaint_detected = any(
        keyword in query_lower or keyword in query
        for keyword in COMPLAINT_KEYWORDS
    )

    if should_escalate(sentiment) or complaint_detected:
        intent = "Complaint"
    else:
        scores = _score_intent(query)

        if max(scores.values()) == 0:
            intent = "Account"
        else:
            intent = max(scores, key=scores.get)

    log_turn(
        state["session_id"],
        "user",
        query,
        language=language,
        sentiment_label=sentiment["label"],
        sentiment_score=sentiment["score"]
    )

    return {
        **state,
        "language": language,
        "sentiment_label": sentiment["label"],
        "sentiment_score": sentiment["score"],
        "intent": intent
    }


def route_from_supervisor(state):

    routes = {
        "Billing": "billing",
        "Technical": "technical",
        "Account": "account",
        "Complaint": "complaint"
    }

    return routes.get(state["intent"], "account")


def _retrieve(state, category):

    retriever = get_retriever()

    return retriever.retrieve(
        state["query"],
        top_k=3,
        category=category
    )


def _maybe_llm(agent_name, state, retrieval, tool_result=None):

    return generate_response(
        agent_name=agent_name,
        user_query=state["query"],
        retrieved_context=retrieval.get("results", []),
        tool_result=tool_result,
        language=state["language"],
        customer_context=state.get("customer_context", "")
    )


def _profile_answer(state, topic):

    profile = state.get("customer_profile") or {}
    language = state.get("language", "en")

    if topic == "plan":

        plan = profile.get("plan_name")
        provider = profile.get("provider")
        price = profile.get("plan_price")
        validity = profile.get("validity_date")
        allowance = profile.get("data_allowance_gb")

        if not any([plan, provider, price, validity, allowance]):
            return None

        if language == "ta":
            parts = ["உங்கள் பதிவுசெய்த சுயவிவரத்தில் உள்ள விவரங்கள்:"]

            if provider:
                parts.append(f"நெட்வொர்க் நிறுவனம்: {provider}")
            if plan:
                parts.append(f"திட்டம்: {plan}")
            if price is not None:
                parts.append(f"விலை: ₹{price}")
            if allowance is not None:
                parts.append(f"தரவு அளவு: {allowance} GB")
            if validity:
                parts.append(f"செல்லுபடியாகும் தேதி: {validity}")

            parts.append(
                "இந்த விவரங்கள் நீங்கள் வழங்கியவை; "
                "நிறுவனத்திடமிருந்து நேரடியாக சரிபார்க்கப்படவில்லை."
            )

            return "\n".join(parts)

        parts = ["Here are the details in your saved customer profile:"]

        if provider:
            parts.append(f"Provider: {provider}")
        if plan:
            parts.append(f"Plan: {plan}")
        if price is not None:
            parts.append(f"Plan price: ₹{price}")
        if allowance is not None:
            parts.append(f"Data allowance: {allowance} GB")
        if validity:
            parts.append(f"Validity date: {validity}")

        parts.append(
            "These details were supplied by you and have not been "
            "verified against your telecom operator's systems."
        )

        return "\n".join(parts)

    if topic == "balance":

        if language == "ta":
            return (
                "உங்கள் தற்போதைய நேரடி மொபைல் பேலன்ஸை "
                "சரிபார்க்க எனக்கு தொலைத்தொடர்பு நிறுவனத்தின் "
                "அங்கீகரிக்கப்பட்ட API இணைப்பு தேவை. "
                "தற்போது அந்த இணைப்பு இல்லை. உங்கள் operator "
                "ஆப் அல்லது அதிகாரப்பூர்வ USSD சேவையைப் பயன்படுத்தவும்."
            )

        return (
            "I can't access your live mobile balance yet because "
            "this application is not connected to your telecom "
            "operator's authorized account API. Please check your "
            "operator's official app or USSD service."
        )

    if topic == "data":

        if language == "ta":
            return (
                "உங்கள் சுயவிவரத்தில் உள்ள மொத்த data allowance "
                f"{profile.get('data_allowance_gb')} GB. "
                "ஆனால் தற்போது மீதமுள்ள data அளவை நேரடியாக "
                "சரிபார்க்க operator API இணைப்பு தேவை."
            )

        allowance = profile.get("data_allowance_gb")

        if allowance is not None:
            return (
                f"Your saved profile lists a total data allowance "
                f"of {allowance} GB. I cannot check your live "
                "remaining data without an authorized operator API."
            )

        return (
            "Your data allowance is not available in your saved "
            "profile. Please add your plan details or check your "
            "operator's official app for live usage."
        )

    if topic == "validity":

        validity = profile.get("validity_date")

        if not validity:
            if language == "ta":
                return (
                    "உங்கள் சுயவிவரத்தில் திட்டத்தின் செல்லுபடியாகும் "
                    "தேதி பதிவு செய்யப்படவில்லை."
                )

            return (
                "Your plan validity date is not saved in your profile. "
                "Please check your operator's official app for the "
                "current validity."
            )

        if language == "ta":
            return (
                f"உங்கள் சுயவிவரத்தில் உள்ள செல்லுபடியாகும் தேதி: "
                f"{validity}. இது operator மூலம் சரிபார்க்கப்படவில்லை."
            )

        return (
            f"Your saved profile lists the validity date as {validity}. "
            "This date has not been verified with your operator."
        )

    return None


def _create_ticket_for_query(state, category, reason, priority="normal"):

    return create_ticket(
        session_id=state["session_id"],
        category=category,
        priority=priority,
        reason=reason,
        query=state["query"],
        conversation_context=state.get("customer_context", ""),
        sentiment_label=state.get("sentiment_label"),
        sentiment_score=state.get("sentiment_score")
    )


def _save_response(state, response, agent, retrieval, fallback=None):

    fallback = fallback or {}

    log_turn(
        state["session_id"],
        "assistant",
        response,
        agent=agent,
        intent=state.get("intent"),
        language=state.get("language"),
        retrieval_score=retrieval.get("top_score", 0),
        escalated=bool(fallback.get("escalated"))
    )

    return {
        **state,
        "response": response,
        "agent": agent,
        "retrieval": retrieval,
        **fallback
    }


# ---------------------------------------------------------
# BILLING AGENT
# ---------------------------------------------------------

def billing_node(state):

    retrieval = _retrieve(state, "Billing")
    query = state["query"].lower()
    language = state["language"]

    profile_topic = None

    if any(word in query for word in [
        "current plan", "my plan", "which plan", "plan details",
        "தற்போதைய திட்டம்", "என்னுடைய திட்டம்"
    ]):
        profile_topic = "plan"

    elif any(word in query for word in [
        "balance", "main balance", "account balance", "இருப்பு"
    ]):
        profile_topic = "balance"

    elif any(word in query for word in [
        "remaining data", "data left", "data balance",
        "எஞ்சிய டேட்டா"
    ]):
        profile_topic = "data"

    elif any(word in query for word in [
        "validity", "expiry date", "plan expires", "செல்லுபடி"
    ]):
        profile_topic = "validity"

    response = (
        _profile_answer(state, profile_topic)
        if profile_topic
        else None
    )

    if not response:
        llm_reply = _maybe_llm(
            "Billing Agent",
            state,
            retrieval,
            None
        )

        response = llm_reply

    if not response:

        if language == "ta":
            response = (
                "உங்கள் பில்லிங் தொடர்பான கேள்வியைப் புரிந்துகொண்டேன். "
                "ஆனால் உங்கள் கணக்கில் பணம் செலுத்துதல், ரீசார்ஜ், "
                "ரீஃபண்ட் அல்லது திட்ட மாற்றம் செய்ய operator API "
                "அனுமதி தேவை. தற்போது அந்த இணைப்பு இல்லை."
            )
        else:
            response = (
                "I understand this is a billing-related request. "
                "However, payments, recharges, refunds and plan changes "
                "require an authorized telecom operator API. "
                "That integration is not currently available."
            )

    fallback = {}

    if not retrieval.get("confident") and not profile_topic:
        ticket_id = _create_ticket_for_query(
            state,
            "Billing",
            "low_retrieval_confidence"
        )

        fallback = {
            "ticket_id": ticket_id,
            "escalated": True,
            "priority": "normal"
        }

    return _save_response(
        state,
        response,
        "Billing Agent",
        retrieval,
        fallback
    )


# ---------------------------------------------------------
# TECHNICAL AGENT
# ---------------------------------------------------------

def technical_node(state):

    retrieval = _retrieve(state, "Technical")

    query = state["query"].lower()
    language = state["language"]

    if any(word in query for word in [
        "slow internet", "internet slow", "slow network",
        "internet not working", "no internet", "data not working",
        "slow speed"
    ]):

        if language == "ta":
            response = (
                "இணைய வேகம் குறைவாக இருந்தால் இந்த படிகளை முயற்சிக்கவும்:\n"
                "1. Airplane mode-ஐ 15 விநாடிகள் ON செய்து OFF செய்யவும்.\n"
                "2. மொபைலை Restart செய்யவும்.\n"
                "3. Mobile Data ON-ல் உள்ளதா பார்க்கவும்.\n"
                "4. Network mode-ஐ 4G/5G Auto-வாக அமைக்கவும்.\n"
                "5. வேறு இடத்தில் signal மற்றும் வேகத்தைச் சோதிக்கவும்.\n"
                "6. பிரச்சினை தொடர்ந்தால் உங்கள் operator-ஐ தொடர்பு கொள்ளவும்.\n\n"
                "குறிப்பு: இந்த செயலி தற்போது live network diagnostics "
                "அல்லது tower outage தகவலுடன் இணைக்கப்படவில்லை."
            )
        else:
            response = (
                "Let's troubleshoot your slow internet:\n"
                "1. Turn Airplane Mode ON for 15 seconds, then OFF.\n"
                "2. Restart your phone.\n"
                "3. Make sure Mobile Data is enabled.\n"
                "4. Set preferred network mode to 4G/5G Auto.\n"
                "5. Test your connection in another location.\n"
                "6. If the issue continues, contact your operator.\n\n"
                "Note: This application is not currently connected to "
                "live network diagnostics or tower outage information."
            )

    elif any(word in query for word in [
        "no signal", "no network", "network unavailable",
        "no service", "signal problem"
    ]):

        if language == "ta":
            response = (
                "Signal பிரச்சினைக்கு:\n"
                "1. Airplane mode-ஐ ON செய்து OFF செய்யவும்.\n"
                "2. SIM சரியாக பொருத்தப்பட்டுள்ளதா பார்க்கவும்.\n"
                "3. Network selection-ஐ Automatic-ஆக மாற்றவும்.\n"
                "4. வேறு இடத்தில் signal உள்ளதா சோதிக்கவும்.\n"
                "5. இன்னும் பிரச்சினை இருந்தால் operator support-ஐ தொடர்பு கொள்ளவும்.\n\n"
                "என்னால் தற்போது live tower status-ஐ சரிபார்க்க முடியாது."
            )
        else:
            response = (
                "Try these steps for your signal problem:\n"
                "1. Toggle Airplane Mode ON and OFF.\n"
                "2. Check that your SIM is inserted correctly.\n"
                "3. Set network selection to Automatic.\n"
                "4. Check signal in another location.\n"
                "5. Contact your operator if the problem continues.\n\n"
                "I cannot currently check live mobile tower status."
            )

    else:

        response = _maybe_llm(
            "Technical Agent",
            state,
            retrieval,
            None
        )

        if not response and retrieval.get("results"):
            response = retrieval["results"][0]["answer"]

        if not response:
            response = (
                "Please describe the technical issue in more detail. "
                "For example, tell me whether calls, mobile data, SMS "
                "or network signal is affected."
                if language == "en"
                else
                "உங்கள் தொழில்நுட்ப பிரச்சினையை இன்னும் தெளிவாகச் "
                "சொல்லுங்கள். Calls, mobile data, SMS அல்லது signal "
                "ஆகியவற்றில் எது பாதிக்கப்பட்டுள்ளது?"
            )

    fallback = {}

    if not retrieval.get("confident"):
        ticket_id = _create_ticket_for_query(
            state,
            "Technical",
            "technical_issue_needs_review"
        )

        fallback = {
            "ticket_id": ticket_id,
            "escalated": True,
            "priority": "normal"
        }

    return _save_response(
        state,
        response,
        "Technical Agent",
        retrieval,
        fallback
    )


# ---------------------------------------------------------
# ACCOUNT AGENT
# ---------------------------------------------------------

def account_node(state):

    retrieval = _retrieve(state, "Account")
    language = state["language"]

    response = _maybe_llm(
        "Account Agent",
        state,
        retrieval,
        None
    )

    if not response:

        if language == "ta":
            response = (
                "உங்கள் கணக்கு தொடர்பான கேள்வியைப் புரிந்துகொண்டேன். "
                "SIM மாற்றம், KYC, number porting போன்ற செயல்களை "
                "செய்ய operator-ன் அங்கீகரிக்கப்பட்ட API மற்றும் "
                "அடையாளச் சரிபார்ப்பு தேவை. தற்போது அவை இணைக்கப்படவில்லை."
            )
        else:
            response = (
                "I understand your account-related request. SIM replacement, "
                "KYC and number porting require an authorized operator "
                "integration and identity verification. These are not "
                "currently connected to this application."
            )

    fallback = {}

    if not retrieval.get("confident"):
        ticket_id = _create_ticket_for_query(
            state,
            "Account",
            "account_query_needs_review"
        )

        fallback = {
            "ticket_id": ticket_id,
            "escalated": True,
            "priority": "normal"
        }

    return _save_response(
        state,
        response,
        "Account Agent",
        retrieval,
        fallback
    )


# ---------------------------------------------------------
# COMPLAINT AGENT
# ---------------------------------------------------------

def complaint_node(state):

    retrieval = _retrieve(state, "Complaint")
    language = state["language"]

    response = _maybe_llm(
        "Complaint Agent",
        state,
        retrieval,
        None
    )

    if not response:

        if language == "ta":
            response = (
                "உங்களுக்கு ஏற்பட்ட சிரமத்திற்கு வருந்துகிறேன். "
                "உங்கள் புகாரை பதிவு செய்ய உதவுகிறேன். "
                "உங்கள் பிரச்சினையைச் சுருக்கமாகவும், எப்போது "
                "தொடங்கியது என்பதையும் தெரிவிக்கவும்."
            )
        else:
            response = (
                "I'm sorry you're experiencing this issue. "
                "I can help record your complaint. Please briefly "
                "describe what happened and when the problem started."
            )

    ticket_id = _create_ticket_for_query(
        state,
        "Complaint",
        "customer_complaint",
        priority="high"
    )

    fallback = {
        "ticket_id": ticket_id,
        "escalated": True,
        "priority": "high"
    }

    return _save_response(
        state,
        response,
        "Complaint Agent",
        retrieval,
        fallback
    )


# ---------------------------------------------------------
# BUILD LANGGRAPH
# ---------------------------------------------------------

def build_graph():

    graph = StateGraph(ConversationState)

    graph.add_node("supervisor", supervisor_node)
    graph.add_node("billing", billing_node)
    graph.add_node("technical", technical_node)
    graph.add_node("account", account_node)
    graph.add_node("complaint", complaint_node)

    graph.add_edge(START, "supervisor")

    graph.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "billing": "billing",
            "technical": "technical",
            "account": "account",
            "complaint": "complaint"
        }
    )

    graph.add_edge("billing", END)
    graph.add_edge("technical", END)
    graph.add_edge("account", END)
    graph.add_edge("complaint", END)

    return graph.compile()


_compiled_graph = None


def get_graph():

    global _compiled_graph

    if _compiled_graph is None:
        _compiled_graph = build_graph()

    return _compiled_graph


# ---------------------------------------------------------
# MAIN FUNCTION CALLED BY FLASK
# ---------------------------------------------------------

def run_turn(
    session_id: str,
    query: str,
    customer_context: str = "",
    customer_profile: Optional[Dict[str, Any]] = None
) -> ConversationState:

    graph = get_graph()

    initial_state: ConversationState = {
        "session_id": session_id,
        "query": query,
        "customer_context": customer_context,
        "customer_profile": customer_profile or {}
    }

    result = graph.invoke(initial_state)

    return result