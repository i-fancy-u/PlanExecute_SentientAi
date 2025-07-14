# Project SentientGrid: An Al Assistant for Manufacturing Operations

SentientGrid is an AI-powered diagnostic assistant that blends **real-time SCADA sensor data** with **PDF-based technical manuals** using large language models for smart routing and synthesis. Built for industrial engineers to troubleshoot equipment efficiently using natural language.

---

## 🚀 Quick Start

### 1. Clone and Set Up

```bash
git clone https://github.com/meethjaswani/SentientGrid_AI
cd SentientGrid_AI
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Add Your API Keys

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
GOOGLE_API_KEY=your_google_gemini_key
```

These are needed for:
- **Groq API** → fallback LLM explanations
- **Gemini API** → generating PDF embeddings

### 3. Run the Agent

```bash
python -m graph.main_orchestrator
```

---

## 🗂️ Project Structure

```
SentientFinal/
├── data/
│   ├── pdf_manuals/         # Raw manuals (PDFs)
│   └── vector_store/        # Generated embeddings
├── graph/
│   ├── main_orchestrator.py # Entry point
│   ├── orchestrator_graph.py# LangGraph logic
│   ├── shared_types.py      # Shared AgentState structure
│   └── synthesizer_node.py  # Combines SCADA + manual output
├── manual/
│   ├── create_vector_store.py   # PDF to vector pipeline
│   └── manual_search_tool.py   # Query vector DB
├── scada/
│   ├── generate_scada_db.py    # Simulated sensor database
│   └── scada_query_tool.py     # SCADA query + LLM fallback
├── .env
├── README.md
└── requirements.txt
```

---

## 💡 What It Can Do

SentientGrid answers complex technical questions by routing queries through:

- 🔧 **SCADA Tool** → for sensor values like pressure, temperature, RPM
- 📘 **Manual Tool** → for safety steps, troubleshooting, procedures
- 🧠 **LLM Synthesizer** → combines both if needed for a complete answer

### Examples

#### 1. SCADA Only
```
🔍 What is the temperature in June?
📊 SCADA Insight: Avg 28.5°C, Range 26–33°C.
```

#### 2. Manual Only
```
🔍 How do I fix a leak?
📘 Manual Insight: Tighten inlet seals, see Page 12 of KUKA Manual.
```

#### 3. SCADA + Manual
```
🔍 Pressure is high, what should I do?
📊 SCADA: 58 psi → borderline high
📘 Manual: Follow valve release procedure (Page 6)
```

---

## 🧭 Flow Overview

```
User Query
   ↓
LLM Router → scada_only / manual_only / both
   ↓
[SCADA Tool] + [Manual Tool]
   ↓
Synthesizer Node
   ↓
✅ Final Answer
```

---

## 🔧 Dev Utilities

### Regenerate SCADA DB

```bash
python -m scada.generate_scada_db
```

### Rebuild Vector Store

```bash
python -c "from manual.create_vector_store import VectorStoreManager; VectorStoreManager().run_full_pipeline()"
```

---

## 🛠️ Requirements

- Python 3.11+
- `.env` with `GROQ_API_KEY` and `GOOGLE_API_KEY`
- Optional: place any PDFs in `data/pdf_manuals/` to enable manual lookup

---

## 🐛 Troubleshooting

| Problem                          | Reason                            | Fix                              |
|----------------------------------|-----------------------------------|----------------------------------|
| `No module named 'pandas'`       | Missing package                   | `pip install -r requirements.txt` |
| `No PDF documents found`         | No manuals in `data/pdf_manuals/` | Add at least 1 PDF               |
| `Expected dict, got ...`         | Router returning string, not dict | Use LangGraph-compliant routing  |
| `GROQ_API_KEY not found`         | Missing `.env` or key             | Create `.env` with key           |

---

## 🧪 Suggested Prompts to Try

```text
"What is the average load in May?"
"How do I calibrate the sensor?"
"Compressor pressure is fluctuating — what could be wrong?"
"What's the safety procedure for high RPM shutdown?"
```
