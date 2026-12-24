# ZeraDesk AI

### Intelligent Multilingual Telecom Customer Support Assistant

\<p align="center">   \<a href="[https://zeradesk-ai.onrender.com/](https://zeradesk-ai.onrender.com/)">     \<img src="[https://img.shields.io/badge/LIVE%20DEMO-Open%20Application-00C853?style=for-the-badge&logo=render&logoColor=white](https://img.shields.io/badge/LIVE%20DEMO-Open%20Application-00C853?style=for-the-badge\&logo=render\&logoColor=white)" alt="Live Demo"/>   \</a>   \<a href="[https://github.com/shahanakarthikeyan-ai/ZeraDesk-AI](https://github.com/shahanakarthikeyan-ai/ZeraDesk-AI)">     \<img src="[https://img.shields.io/badge/GITHUB-View%20Repository-181717?style=for-the-badge&logo=github](https://img.shields.io/badge/GITHUB-View%20Repository-181717?style=for-the-badge\&logo=github)" alt="GitHub"/>   \</a> \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat\&logo=python\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Flask-Backend-black?style=flat&logo=flask](https://img.shields.io/badge/Flask-Backend-black?style=flat\&logo=flask)" />   \<img src="[https://img.shields.io/badge/LangGraph-Multi--Agent-1C3C3C?style=flat](https://img.shields.io/badge/LangGraph-Multi--Agent-1C3C3C?style=flat)" />   \<img src="[https://img.shields.io/badge/RAG-Information%20Retrieval-7B61FF?style=flat](https://img.shields.io/badge/RAG-Information%20Retrieval-7B61FF?style=flat)" />   \<img src="[https://img.shields.io/badge/SQLite-Database-003B57?style=flat&logo=sqlite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat\&logo=sqlite)" />   \<img src="[https://img.shields.io/badge/Deployment-Render-46E3B7?style=flat&logo=render](https://img.shields.io/badge/Deployment-Render-46E3B7?style=flat\&logo=render)" /> \</p>

ZeraDesk AI is an AI-powered telecom customer support application designed to make customer interactions more efficient through intelligent query routing, specialized support agents, retrieval-based responses, sentiment analysis, and automated support ticket generation.

The application supports **English and Tamil** interactions and provides a centralized conversational interface for common telecom support requests.

---

## Live Application

**Try ZeraDesk AI:** [https://zeradesk-ai.onrender.com/](https://zeradesk-ai.onrender.com/)

Explore the application through the live deployment.

---

## Overview

Traditional telecom customer support systems often involve repetitive queries, manual request classification, and delays in routing customer issues.

ZeraDesk AI addresses these challenges using a modular multi-agent architecture. A Supervisor Agent analyzes incoming customer messages and routes them to the appropriate specialized support agent.

The application combines conversational AI, knowledge retrieval, customer profile management, sentiment analysis, and support ticket handling in one web-based system.

## Key Features

- **Multi-Agent Architecture:** Specialized agents handle billing, technical, account, and complaint-related requests.
- **Intelligent Query Routing:** A Supervisor Agent identifies customer intent and directs requests to the appropriate agent.
- **Bilingual Interaction:** Supports customer conversations in English and Tamil.
- **Retrieval-Augmented Responses:** Retrieves relevant information from a telecom knowledge base.
- **Sentiment Analysis:** Analyzes customer sentiment and identifies conversations that may require escalation.
- **Automated Ticket Generation:** Creates support tickets when requests require additional assistance or retrieval confidence is low.
- **Customer Portal:** Includes customer registration, login, and profile management.
- **Conversation History:** Maintains conversation records for session-based interactions.
- **Dashboard Analytics:** Provides ticket and support activity statistics.
- **Voice Interaction:** Includes browser-based speech interaction components.

## Multi-Agent Architecture

| Agent            | Responsibility                                                  |
| ---------------- | --------------------------------------------------------------- |
| Supervisor Agent | Analyzes customer queries and routes requests                   |
| Billing Agent    | Handles billing, recharge, payment, and plan-related queries    |
| Technical Agent  | Assists with network, connectivity, and troubleshooting queries |
| Account Agent    | Handles account and customer profile-related requests           |
| Complaint Agent  | Processes complaints and identifies escalation requirements     |

The Supervisor Agent coordinates the workflow and ensures that customer requests are processed by the relevant specialized agent.

## System Workflow

1. Customer submits a query through the web interface.
2. The Supervisor Agent analyzes the query and identifies the language and intent.
3. Sentiment analysis evaluates the customer's message.
4. The request is routed to the appropriate specialized agent.
5. The agent retrieves relevant information from the knowledge base.
6. The system generates a contextual response using the configured LLM provider or fallback response mechanism.
7. Support tickets are created when escalation or additional assistance is required.
8. Conversation details are stored for session-based history and monitoring.

## Technology Stack

| Category                | Technologies                |
| ----------------------- | --------------------------- |
| Programming Language    | Python                      |
| Backend Framework       | Flask                       |
| Agent Orchestration     | LangGraph                   |
| Machine Learning        | Scikit-learn                |
| Retrieval System        | RAG, TF-IDF-based retrieval |
| LLM Integration         | Groq, OpenAI, Anthropic     |
| Database                | SQLite                      |
| Real-Time Communication | Flask-SocketIO              |
| Environment Management  | Python Dotenv               |
| Frontend                | HTML, CSS, JavaScript       |
| Deployment              | Render                      |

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

### Prerequisites

- Python 3.10 or later
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/shahanakarthikeyan-ai/ZeraDesk-AI.git
```

### 2. Navigate to the project directory

```bash
cd ZeraDesk-AI
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root.

Example configuration:

```env
FLASK_SECRET_KEY=your_secure_secret_key

LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key
```

Supported LLM providers:

- Groq
- OpenAI
- Anthropic

Configure the provider and its corresponding API key. The application can also run without an LLM API key using its retrieval and fallback response mechanisms.

**Security:** Never commit `.env` files, API keys, or secret credentials to GitHub.

### 7. Run the application

```bash
python run.py
```

Open your browser:

```text
http://localhost:5000
```

## Deployment

ZeraDesk AI is deployed using Render.

**Live URL:** [https://zeradesk-ai.onrender.com/](https://zeradesk-ai.onrender.com/)

Deployment configuration:

| Setting       | Value                             |
| ------------- | --------------------------------- |
| Runtime       | Python 3                          |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app`                |
| Branch        | `main`                            |

For hosted LLM responses, configure the required provider and API key in the deployment environment variables.

When an external LLM provider is not configured or unavailable, the application can fall back to its retrieval-based and template response mechanisms.

## Screenshots

### Application Dashboard



### Customer Chat Interaction



## Important Implementation Notes

- This project is a demonstration of an AI-assisted telecom support workflow.
- It is not connected to live telecom operator billing, recharge, payment, or network diagnostic systems.
- Customer profile details are user-provided and are not independently verified against telecom operator databases.
- Customer registration does not verify phone ownership through OTP.
- Live operator actions require authorized external API integrations.

## Future Enhancements

- Integration with authorized telecom operator APIs.
- Advanced multilingual embedding models.
- Enhanced conversational memory.
- Improved sentiment classification.
- Real-time telecom service monitoring.
- Expanded analytics and reporting.
- Production-grade authentication and verification.

## Author

**Shahana Karthikeyan**

Artificial Intelligence & Data Science
AI/ML | Generative AI | Multi-Agent Systems

- **GitHub:** [https://github.com/shahanakarthikeyan-ai](https://github.com/shahanakarthikeyan-ai)
- **LinkedIn:** [https://linkedin.com/in/shahana-k-7ba7aa2b6](https://linkedin.com/in/shahana-k-7ba7aa2b6)

---

\<p align="center">
&#x20; \<strong>ZeraDesk AI — Smarter Conversations. Better Customer Support.\</strong>
\</p>
