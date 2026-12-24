# ZeraDesk AI

### Intelligent Multilingual Telecom Customer Support Assistant

<p align="center">
  <a href="https://zeradesk-ai.onrender.com/">
    <img src="https://img.shields.io/badge/LIVE%20DEMO-Open%20Application-00C853?style=for-the-badge&logo=render&logoColor=white" alt="Live Demo"/>
  </a>
  <a href="https://github.com/shahanakarthikeyan-ai/ZeraDesk-AI">
    <img src="https://img.shields.io/badge/GITHUB-View%20Repository-181717?style=for-the-badge&logo=github" alt="GitHub"/>
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Flask-Backend-black?style=flat&logo=flask"/>
  <img src="https://img.shields.io/badge/LangGraph-Multi--Agent-1C3C3C?style=flat"/>
  <img src="https://img.shields.io/badge/RAG-Information%20Retrieval-7B61FF?style=flat"/>
  <img src="https://img.shields.io/badge/SQLite-Database-003B57?style=flat&logo=sqlite"/>
  <img src="https://img.shields.io/badge/Deployment-Render-46E3B7?style=flat&logo=render"/>
</p>

---

## Overview

ZeraDesk AI is an AI-powered multilingual telecom customer support application designed to streamline customer interactions through intelligent query classification, multi-agent orchestration, knowledge retrieval, sentiment analysis, and automated support ticket generation.

The system uses a specialized agent-based architecture to process customer requests and route them to the appropriate support module. It provides a centralized conversational interface supporting **English and Tamil** interactions.

The project demonstrates how Generative AI, Retrieval-Augmented Generation (RAG), and multi-agent workflows can be applied to telecom customer support automation.

## Live Application

<text>**Live Demo:** https://zeradesk-ai.onrender.com/</text>

Explore the deployed application and experience the customer support interface.

## Key Features

- **Multi-Agent Architecture:** Specialized agents manage billing, technical, account, and complaint-related requests.
- **Intelligent Query Routing:** A Supervisor Agent identifies customer intent and assigns requests to the appropriate agent.
- **Multilingual Support:** Supports English and Tamil customer interactions.
- **Retrieval-Augmented Generation:** Retrieves relevant information from a telecom knowledge base to support contextual responses.
- **Sentiment Analysis:** Evaluates customer messages to identify potential dissatisfaction and escalation requirements.
- **Automated Ticket Generation:** Creates support tickets for requests requiring additional assistance.
- **Customer Management:** Provides customer registration, login, and profile management functionality.
- **Conversation History:** Maintains conversation records for session-based interactions.
- **Dashboard Analytics:** Displays support activity and ticket-related information.
- **Voice Interaction:** Includes browser-based speech interaction components.

## Multi-Agent Architecture

The system follows a modular architecture in which a Supervisor Agent coordinates multiple specialized agents.

| Agent | Responsibility |
|---|---|
| Supervisor Agent | Analyzes customer queries and routes requests |
| Billing Agent | Handles billing, recharge, payment, and plan-related queries |
| Technical Agent | Assists with network, connectivity, and troubleshooting queries |
| Account Agent | Handles customer account and profile-related requests |
| Complaint Agent | Processes complaints and identifies escalation requirements |

### Agent Workflow

1. Customer submits a query through the web interface.
2. The Supervisor Agent analyzes the incoming request.
3. The system identifies customer intent and evaluates sentiment.
4. The query is routed to the relevant specialized agent.
5. The agent retrieves relevant information from the knowledge base.
6. A contextual response is generated using the configured LLM provider or fallback response mechanism.
7. Support tickets are generated when additional assistance or escalation is required.
8. Conversation details are maintained for session-based history.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Agent Orchestration | LangGraph |
| Machine Learning | Scikit-learn |
| Retrieval System | RAG, TF-IDF-based retrieval |
| LLM Integration | Groq, OpenAI, Anthropic |
| Database | SQLite |
| Real-Time Communication | Flask-SocketIO |
| Environment Management | Python Dotenv |
| Frontend | HTML, CSS, JavaScript |
| Deployment | Render |

## Application Screenshots

### Dashboard

![ZeraDesk AI Dashboard](Dashboard.png)

### Chat Interaction

![ZeraDesk AI Chat Interaction](Chat%20Interaction.png)

## Project Structure

```text
ZeraDesk-AI/
│
├── agents/
│   ├── graph.py
│   ├── tools.py
│   └── llm_client.py
│
├── database/
│   ├── db.py
│   └── customer_db.py
│
├── rag/
│   ├── retriever.py
│   └── faq_data.json
│
├── sentiment/
│   └── analyzer.py
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── templates/
│
├── screenshots/
│
├── .env.example
├── .gitignore
├── app.py
├── run.py
├── requirements.txt
└── README.md
```

## Getting Started

Follow these steps to run ZeraDesk AI locally.

### Prerequisites

- Python 3.10 or later
- Git
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/shahanakarthikeyan-ai/ZeraDesk-AI.git
```

### 2. Navigate to the Project Directory

```bash
cd ZeraDesk-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root directory.

Example:

```env
FLASK_SECRET_KEY=your_secure_secret_key

LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key
```

Configure the LLM provider and its corresponding API key if required by your application setup.

The application also includes retrieval-based and fallback response mechanisms for operation without an external LLM API.

**Security:** Never upload `.env` files, API keys, passwords, or secret credentials to a public repository.

### 7. Run the Application

```bash
python run.py
```

Open the application in your browser:

```text
http://localhost:5000
```

## Deployment

ZeraDesk AI is deployed using **Render**.

**Live Application:** https://zeradesk-ai.onrender.com/

### Deployment Configuration

| Configuration | Value |
|---|---|
| Hosting Platform | Render |
| Runtime | Python 3 |
| Branch | main |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app` |

For external LLM functionality, configure the relevant provider credentials through the deployment environment variables.

If the external provider is unavailable or not configured, the application may use its retrieval-based and template response mechanisms.

## Important Implementation Notes

- ZeraDesk AI is a demonstration of an AI-assisted telecom customer support workflow.
- It is not connected to live telecom operator billing, recharge, payment, or network diagnostic systems.
- Customer profile information is user-provided and is not independently verified against telecom operator databases.
- Customer registration does not verify phone ownership through OTP.
- Real telecom service operations require authorized external API integrations.
- AI-generated responses should be validated before being used in real customer support environments.

## Future Enhancements

- Integration with authorized telecom operator APIs.
- Advanced multilingual embedding models.
- Enhanced conversational memory.
- Improved sentiment classification and escalation.
- Real-time telecom service monitoring.
- Expanded analytics and reporting.
- Production-grade authentication and identity verification.

## Author

**Shahana Karthikeyan**

Artificial Intelligence & Data Science

AI/ML | Generative AI | Multi-Agent Systems

- **GitHub:** https://github.com/shahanakarthikeyan-ai
- **LinkedIn:** https://linkedin.com/in/shahana-k-7ba7aa2b6

---

<p align="center">
  <strong>ZeraDesk AI — Smarter Conversations. Better Customer Support.</strong>
</p>
