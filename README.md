# Digital CEO AI – Multi-Agent Virtual Boardroom

Digital CEO AI is a production-ready boardroom application where multiple specialized AI executives (CFO, CTO, CMO, COO, Risk Agent) debate and collaborate under the orchestration of a CEO Agent to help founders and businesses make critical strategic decisions.

# Digital CEO AI – Multi-Agent Virtual Boardroom

## 🌐 Live Demo

👉 https://digital-ceo-ai-1.onrender.com

## Architecture & Workflows

```
                           [Founder / User]
                                  │
                       Convenes Boardroom via UI
                                  │
                                  ▼
                         [Streamlit Frontend]
                                  │
                            POST /api/analyze
                                  │
                                  ▼
                         [FastAPI Backend]
                                  │
             ┌────────────┬───────┼────────────┬────────────┐
             ▼            ▼       ▼            ▼            ▼
           [CFO]        [CTO]   [CMO]        [COO]        [Risk]
             │            │       │            │            │
      Uses: FinCalc       │  Uses: Market      │       Uses: SWOT
             │            │       │            │            │
             └────────────┼───────┴────────────┼────────────┘
                          ▼                    ▼
                    Specialist Briefs saved to SQLite DB
                                  │
                                  ▼
                         [CEO synthesis]
                                  │
                     Uses: PDF Report Generator
                                  │
                                  ▼
                         Prints PDF Report
```

- **CEO Agent (Chairman)**: Consolidates specialist briefs, builds summaries, and outputs the final recommendation.
- **CFO Agent**: Analyzes ROI, pricing models, break-even unit economics, and cash burn.
- **CTO Agent**: Recommends stack structure, complexity timelines, and engineering milestones.
- **CMO Agent**: Analyzes regional growth (CAGR), market size, customer acquisition channels, and competitors.
- **COO Agent**: Highlights scaling bottlenecks, operational workflows, and legal requirements.
- **Risk Agent**: Generates SWOT assessments and risk-mitigation vectors.

## Core Stack

- **AI Framework**: Google Agent Development Kit (ADK) for Python & Gemini API
- **API Services**: FastAPI
- **Tool Protocol**: Model Context Protocol (FastMCP)
- **Database**: SQLite3
- **Frontend Dashboard**: Streamlit
- **Reports**: ReportLab PDF generator

---

## Local Setup

### 1. Prerequisites
- **Python 3.10 to 3.13**
- A **Gemini API Key** from [Google AI Studio](https://aistudio.google.com/)

### 2. Install Dependencies
Clone the repository and set up a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

### 4. Run the Boardroom App
Convene the boardroom using our unified process manager:
```bash
python start.py
```
This script will concurrently launch:
- The **FastAPI Backend** on [http://localhost:8000](http://localhost:8000)
- The **Streamlit Dashboard** on [http://localhost:8501](http://localhost:8501)

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Docker Deployment

You can build and package the entire multi-agent app as a container:

### Build Container
```bash
docker build -t digital-ceo-ai .
```

### Run Container
```bash
docker run -p 8501:8501 -p 8000:8000 --env GEMINI_API_KEY=your_actual_gemini_api_key digital-ceo-ai
```
Access the Streamlit app at `http://localhost:8501`.

---

## Sample Boardroom Scenarios

Convene the boardroom and test the AI executives with these scenario prompts:
- *Should I launch my AI SaaS startup in India or the US?*
- *Should we build a subscription B2B software or a D2C e-commerce shop?*
- *Should we hire 3 more developers or spend the capital on paid marketing channels?*
- *Which product feature should we build first: Enterprise Security or Mobile App?*
