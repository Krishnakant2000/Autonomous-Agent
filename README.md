# Autonomous AI Agent — Professional Document Generation Engine

An enterprise-grade, stateful Autonomous AI Agent built with **Python 3**, **FastAPI**, **Pydantic**, and **Google Gemini 2.5 Flash**. The agent accepts open-ended natural language requests, autonomously formulates a structured execution plan, orchestrates external Python tools for corporate compliance and financial calculations, performs quality assurance self-checks, and compiles executive-ready Microsoft Word (`.docx`) documents.

---

## 🚀 Key Engineering Features & Improvements

This project implements a **Triple-Layer Engineering Enhancement** designed to solve the common pitfalls of single-pass LLM generation (hallucination, structural collapse, and rate-limiting failures):

1. **Multi-Step Autonomous Planning:** Instead of dumping unstructured text, the agent acts as a Technical Program Manager. It parses open-ended prompts into a validated Pydantic schema (`AgentPlan`), generating a sequential TODO list of 4 to 6 core sections with assigned execution tools.
2. **Dynamic Tool Orchestration:** The agent autonomously identifies when a task requires deterministic calculations or internal corporate policies. It invokes a registered tool suite (`TOOL_REGISTRY`):
   * `search_company_kb`: Injects mock internal governance rules (AWS multi-region requirements, SOC2 compliance, standard SOP layouts).
   * `calculate_budget_estimate`: Computes exact engineering labor costs and automatically applies a mandatory 15% financial contingency buffer.
3. **Resilient Error Handling & Graceful Degradation:**
   * **Exponential Backoff & Retry Engine:** Intercepts cloud provider HTTP 503 (High Demand) and 429 (Rate Limit) errors, doubling the retry delay up to 6 ceilings without crashing the server.
   * **API Pacing Governor:** Enforces inter-stage cooldown buffers (`time.sleep`) to prevent token bucket exhaustion during rapid-fire task loops.
   * **Graceful Degradation:** If the secondary Stage 3 QA Reflection audit times out due to cloud throttling, the system catches the error, logs an architectural warning, and successfully compiles the primary document sections sitting in memory.

---

## 🏗️ Architecture & Workflow

```text
[User Request (POST /agent)] 
       │
       ▼
┌────────────────────────────────────────────────────────┐
│ Stage 1: Autonomous Planner                            │
│ Parses request ➔ Generates Pydantic Task List (TODOs)  │
└────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────┐
│ Stage 2: Orchestrated Task Executor                    │
│ Iterates TODOs ➔ Triggers Tools (KB/Budget) ➔ Drafts  │
└────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────┐
│ Stage 3: QA Reflection & Self-Healing Audit            │
│ Evaluates draft against original prompt ➔ Adds Addendum│
│ (Protected by Graceful Degradation Shield)             │
└────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────┐
│ Stage 4: XML Document Compiler                         │
│ Builds custom-styled .docx (Typography, Padding, Tables)│
└────────────────────────────────────────────────────────┘
       │
       ▼
[Downloadable Deliverable (GET /download/{filename})]
```

##  📂 Project Structure
```
autonomous-agent-project/
├── app/
│   ├── main.py              # FastAPI Application & REST Endpoints
│   ├── schemas.py           # Pydantic Data Contracts & State Models
│   ├── agent.py             # 3-Stage Autonomous Loop & Resilience Engine
│   ├── tools.py             # Tool Suite (Knowledge Base & Budget Calculator)
│   └── docx_builder.py      # XML-based Word Document Generator
├── outputs/                 # Auto-generated .docx deliverables (.gitkeep)
├── .gitignore               # Security & IDE exclusion rules
├── requirements.txt         # Project dependencies
└── README.md                # Project documentation
```


##  🛠️ Setup & Installation
1. **Clone & Isolate Environment**
```
git clone https://github.com/Krishnakant2000/Autonomous-Agent.git
cd autonomous-agent
```

# Create and activate virtual environment
python3 -m venv venv

**On Windows (PowerShell):**
.\venv\Scripts\Activate.ps1

**On macOS/Linux:** 
source venv/bin/activate

2. **Install Dependencies**
```
pip install -r requirements.txt
```

3. **Configure Environment Variables**
Create a .env file in the root project directory and add your Google AI Studio key:
```
GEMINI_API_KEY=YourActualKeyHere
```

4. **Launch the Server**
```
uvicorn app.main:app --reload --port 8000
```

## 🧪 API Documentation & How to Test
Once Uvicorn is running, access the interactive Swagger UI interface at:
```
👉 http://127.0.0.1:8000/docs
```