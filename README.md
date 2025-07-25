
# ⚙️ SentientGrid - Plan-and-Execute Agent (Phase 1)

This is the Phase 1 implementation of the SentientGrid AI diagnostic system using a **Plan-and-Execute architecture** built with LangGraph and Groq-hosted LLaMA 3 models.

---

## 🧠 What It Does

- Accepts a natural language diagnostic query (e.g., "Why is Filler_01 vibrating?")
- Uses a **Planner Agent** to generate tool-specific steps (SCADA / MANUAL)
- Executes steps **one at a time** using the appropriate tool
- **Replans** based on intermediate results
- Synthesizes a concise diagnostic summary at the end

---

## 🗺️ Architecture

```text
User Query
   ↓
[Planner Agent] → Plan = ["SCADA: check vibration", "MANUAL: search causes"]
   ↓
[Executor Agent] → Runs one step at a time
   ↓
[Replanner Agent] → Modifies or finishes the plan
   ↓
[Synthesizer Node] → Combines SCADA + Manual output into a clear summary
```


### 1. Clone and Set Up

```bash
git clone https://github.com/meethjaswani/PlanExecute_SentientAi.git
cd SentientGrid_AI
python3 -m venv venv
source venv/bin/activate   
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
python -m graph.main_plan_execute
```

```

---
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

