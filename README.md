# Zera Desk AI (TeleAssist)

A working web application implementation of **"Zera Desk AI – Intelligent Telecom
Helpdesk Automation with AI-Based Ticket Generation"** — an agentic, bilingual
(English + Tamil) multi-agent customer support system for telecom operators.

This is a **real, runnable app**: a Flask backend, a LangGraph multi-agent
orchestration layer, a bilingual RAG knowledge base, sentiment-driven
escalation, mock telecom tools, a SQLite ticket store, and a browser chat UI
with voice input/output — matching the architecture described in the paper.

---

## 1. Quick start

```bash
cd zera_desk_ai
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Open **http://localhost:5000** in Chrome or Edge (best Web Speech API support).

That's it — it works immediately with **no API keys**, running in offline
mode (retrieval + template responses). See Section 3 to plug in a real LLM.

---

## 2. How it maps to the paper

| Paper component | Implementation in this app |
|---|---|
| Supervisor Agent (intent routing) | `agents/graph.py :: supervisor_node` — keyword + sentiment-informed routing via a LangGraph conditional edge |
| Billing / Technical / Account / Complaint Agents | `agents/graph.py :: billing_node / technical_node / account_node / complaint_node` |
| Agent tools (`get_balance`, `run_diagnostic`, `create_ticket`, etc.) | `agents/tools.py` — mock tools with the same interface described in the paper, ready to be swapped for real OSS/BSS API calls |
| Bilingual RAG pipeline | `rag/retriever.py` + `rag/faq_data.json` — 50+ bilingual FAQ pairs across Billing/Technical/Account/Complaint/General, retrieved via cosine similarity |
| Confidence-based fallback (ticket creation) | `agents/graph.py :: _apply_fallback` — creates a ticket when retrieval confidence is below threshold, mirroring the paper's 3-level fallback |
| Sentiment analysis + escalation (>0.8 threshold) | `sentiment/analyzer.py` — bilingual lexicon scorer with the same 0.8 escalation threshold as the paper |
| Voice interface (English + Tamil) | `static/js/app.js` — browser **Web Speech API** (`SpeechRecognition` + `speechSynthesis`) for STT/TTS, toggle EN/TA in the header |
| Ticket storage | `database/db.py` — SQLite (`tickets`, `conversations` tables) |
| Response generation (LLM) | `agents/llm_client.py` — pluggable Groq / OpenAI / Anthropic client (see Section 3) |

### Why some components are "stand-ins" rather than the exact paper stack

The paper specifies **Ollama running Llama 3 locally**, **Whisper** for STT,
**gTTS** for TTS, and **intfloat/multilingual-e5-small + ChromaDB** for
embeddings. Those require either a local GPU/model server (Ollama) or
downloading multi-hundred-MB to multi-GB model weights from Hugging Face —
which isn't something that can be bundled into a project zip or guaranteed
to work in every environment.

This app preserves the **exact same architecture, interfaces, and behavior**
(same agents, same fallback thresholds, same escalation logic) while
substituting:
- **Whisper/gTTS → Browser Web Speech API** (works instantly, zero setup, real English + Tamil voice)
- **Ollama/Llama 3 → Pluggable hosted LLM client** (Groq/OpenAI/Anthropic — add one API key)
- **multilingual-e5-small + ChromaDB → TF-IDF cosine similarity** (scikit-learn, fully offline)

Every one of these is a single-file swap point if you later want the exact
paper stack (see Section 4).

---

## 3. Enabling real AI-generated responses (LLM)

By default the app runs in **offline mode**: it retrieves the best-matching
FAQ answer and returns it directly (fast, free, deterministic — good for
demos and grading).

To get real LLM-generated replies:

1. Copy `.env.example` to `.env`
2. Get a **free** API key from [Groq](https://console.groq.com/keys) (closest
   match to the paper's Llama 3 — Groq hosts Llama 3 at very low latency)
3. Set:
   ```
   LLM_PROVIDER=groq
   GROQ_API_KEY=gsk_your_key_here
   ```
4. Restart the app (`python run.py`)

OpenAI and Anthropic are also supported — just set `LLM_PROVIDER=openai` or
`LLM_PROVIDER=anthropic` and the matching `_API_KEY` in `.env`.

The header of the app UI shows a live indicator: **"Live LLM (groq)
connected"** or **"Offline mode"**.

---

## 4. Upgrading toward the exact paper stack (optional, for further research)

- **RAG embeddings**: replace `TfidfVectorizer` in `rag/retriever.py` with
  `sentence-transformers` + `intfloat/multilingual-e5-small`, and store
  vectors in ChromaDB instead of an in-memory matrix.
- **Sentiment analysis**: replace `sentiment/analyzer.py :: analyze()` with a
  `transformers` pipeline using `cardiffnlp/twitter-xlm-roberta-base`.
- **Voice**: replace the browser Web Speech API calls in `static/js/app.js`
  with server-side Whisper (STT) and gTTS (TTS) endpoints if offline/embedded
  voice processing is required.
- **LLM**: point `agents/llm_client.py` at a local Ollama server
  (`http://localhost:11434/api/chat`) running Llama 3, instead of a hosted API.

---

## 5. Project structure

```
zera_desk_ai/
├── app.py                  # Flask app + API routes
├── run.py                  # Entry point
├── agents/
│   ├── graph.py             # LangGraph multi-agent orchestration
│   ├── tools.py              # Mock billing/technical/account tools
│   └── llm_client.py        # Pluggable Groq/OpenAI/Anthropic client
├── rag/
│   ├── faq_data.json        # 50+ bilingual (EN/TA) FAQ pairs
│   └── retriever.py         # TF-IDF cosine-similarity retriever
├── sentiment/
│   └── analyzer.py          # Bilingual lexicon-based sentiment + escalation
├── database/
│   └── db.py                 # SQLite: tickets + conversation logs
├── templates/index.html      # Chat UI
├── static/css/style.css
├── static/js/app.js          # Chat logic + Web Speech API voice I/O
├── requirements.txt
└── .env.example
```

---

## 6. API reference (for your own extensions / academic write-up)

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/chat` | `{ "message": "...", "session_id": "..." }` → routes through the multi-agent graph, returns response + agent + intent + sentiment + ticket info |
| `GET` | `/api/tickets?session_id=...` | List tickets for a session |
| `GET` | `/api/history?session_id=...` | Full conversation log |
| `GET` | `/api/stats` | Aggregate metrics (autonomous resolution rate, ticket counts, intent breakdown) — useful for reproducing the paper's Table 1/2 style evaluation |

---

## 7. Deploying it live (so you can share a link, e.g. for a demo/viva)

**Render (free tier, matches your earlier Scout project deployment):**
1. Push this folder to a GitHub repo.
2. On [render.com](https://render.com) → New → Web Service → connect the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app` (add `gunicorn` to `requirements.txt` first)
5. Add your `GROQ_API_KEY` / `LLM_PROVIDER` as environment variables in Render's dashboard.

---

## 8. Notes for your academic report

- The `/api/stats` endpoint reproduces the paper's Autonomous Resolution
  Rate (ARR) definition live from real conversation data, so you can screenshot
  actual numbers from your own test runs instead of only citing the paper's
  reported 68%.
- All fallback/escalation thresholds (`0.8` sentiment, retrieval confidence)
  are defined as named constants (`ESCALATION_THRESHOLD`,
  `RETRIEVAL_FALLBACK_THRESHOLD`) so you can cite exact values and justify
  any changes you make during evaluation.


## UI and voice experience update

The refreshed interface uses a bright light theme with responsive layouts. Voice input uses the browser Web Speech API when supported (Chrome/Edge recommended). Choose EN/TA to switch between Indian English and Tamil recognition. Recognized speech is placed in the message field for review/editing before sending. Spoken assistant replies can be toggled with the speaker button. Microphone access generally requires localhost or HTTPS and browser permission.


## Customer accounts and personalized support (added)

Open `/customer` to register or sign in. Customers may voluntarily enter their provider,
plan name, plan price, validity date, data allowance and support notes. These details are
stored in a separate SQLite database (`database/customers.sqlite3`) and are supplied by
the customer; they are **not fetched from Jio/Airtel/Vi or verified against an operator**.
When signed in, the profile context is passed to the LangGraph response-generation layer
so a configured LLM can use it to personalize replies.

### Important limitations and production requirements
- This build uses password authentication. It does **not** send SMS OTPs and does not
  verify that a user owns the entered phone number.
- No telecom operator CRM/API is connected. Real plan, balance, data-usage and network
  diagnostics cannot be independently retrieved without an authorized operator API.
- Do not enter Aadhaar, payment-card details, OTPs, passwords used elsewhere, or other
  sensitive information in support notes.
- Before public deployment: set a long random `FLASK_SECRET_KEY`, use HTTPS, deploy behind
  a production WSGI server, add CSRF protection/rate limiting, configure database backups,
  define a privacy/retention policy, and arrange appropriate consent and legal review.
- The existing telecom tools in `agents/tools.py` remain simulated. Do not represent their
  output as live operator data.
