# ZeraDesk AI
### Intelligent Multilingual Telecom Customer Support Assistant

[![Live Demo](https://img.shields.io/badge/Live-Demo-00C853?style=for-the-badge&logo=render&logoColor=white)](https://zeradesk-ai.onrender.com/)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github)](https://github.com/shahanakarthikeyan-ai/ZeraDesk-AI)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Backend-black?style=flat&logo=flask)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic_AI-1C3C3C?style=flat)
![License](https://img.shields.io/badge/Status-Active_Project-blue?style=flat)

ZeraDesk AI is an intelligent, multilingual telecom customer support system designed to automate customer interactions through a multi-agent architecture. It routes customer queries to specialized AI agents, retrieves relevant information, and generates contextual responses through a centralized conversational interface.

**Live Application:** https://zeradesk-ai.onrender.com/

---

## Overview

Traditional telecom support systems often rely on manual routing and repetitive workflows. ZeraDesk AI addresses these challenges through an agent-based architecture that categorizes incoming requests and delegates them to specialized agents.

The system supports customer queries across multiple service domains, with a supervisor agent coordinating the interaction flow.

## Key Features

- **Multi-Agent Architecture:** Dedicated agents for different telecom support operations.
- **Intelligent Query Routing:** Supervisor agent identifies the appropriate support category.
- **Multilingual Support:** Designed to handle customer interactions across languages.
- **Contextual Responses:** Retrieval-based information access and response generation.
- **Conversational Interface:** Interactive web-based customer support experience.
- **Voice Integration:** Supports voice-related interaction components.
- **Modular Design:** Independent agent components for easier maintenance and extension.

## Agent Architecture

| Agent | Responsibility |
|---|---|
| Supervisor Agent | Analyzes and routes incoming queries |
| Billing Agent | Handles billing and payment-related queries |
| Technical Agent | Assists with technical issues |
| Account Agent | Handles account-related requests |
| Complaint Agent | Processes customer complaints |

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Agent Orchestration | LangGraph |
| AI Framework | LangChain |
| Machine Learning | Scikit-learn |
| Real-time Communication | Flask-SocketIO |
| Environment Management | Python Dotenv |
| Frontend | Web-based interface |

## System Workflow

1. Customer submits a query through the web interface.
2. The Supervisor Agent analyzes the incoming request.
3. The query is routed to the relevant specialized agent.
4. The selected agent processes the request using available retrieval and response-generation components.
5. The response is returned to the customer through the conversational interface.

## Getting Started

### Prerequisites

- Python 3.10+
- Git
- pip

### Installation

```bash
git clone https://github.com/shahanakarthikeyan-ai/ZeraDesk-AI.git

cd ZeraDesk-AI

python -m venv venv
```

Activate the virtual environment.

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root and configure the variables required by your selected LLM provider.

```env
FLASK_SECRET_KEY=your_secret_key
GROQ_API_KEY=your_groq_api_key
```

Do not commit API keys or secret credentials to GitHub.

### Run the Application

Use the startup command corresponding to your project's actual entry point:

```bash
python app.py
```

Open the local application in your browser using the address displayed in the terminal.

## Live Deployment

ZeraDesk AI is deployed on Render.

**Try the application:** https://zeradesk-ai.onrender.com/

The deployed application may use offline retrieval and template-based responses when an external LLM provider is not configured.

## Project Highlights

- Multi-agent orchestration for telecom customer support.
- Modular architecture for domain-specific query handling.
- Integration of conversational AI and retrieval-based processing.
- Deployment of a Python-based web application.

## Future Enhancements

- Expanded multilingual language support.
- Improved conversational memory.
- Enhanced knowledge-base retrieval.
- Additional telecom service integrations.
- Advanced analytics and customer interaction monitoring.

## Author

**Shahana Karthikeyan**

Artificial Intelligence & Data Science | AI/ML & Generative AI

- GitHub: https://github.com/shahanakarthikeyan-ai
- LinkedIn: https://linkedin.com/in/shahana-k-7ba7aa2b6

---

*Developed as an AI-powered conversational support solution exploring multi-agent systems, intelligent routing, and practical Generative AI applications.*

## Screenshots

### Dashboard
![ZeraDesk AI Dashboard](Dashboard.png)

### Chat Interaction
![ZeraDesk AI Chat Interaction](Chat%20Interaction.png)
