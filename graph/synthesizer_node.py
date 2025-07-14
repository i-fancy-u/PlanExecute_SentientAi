# graph/synthesizer_node.py
import os
import requests
from dotenv import load_dotenv
from graph.shared_types import AgentState

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def synthesize(state: AgentState) -> AgentState:
    question = state["user_question"]
    scada = state.get("scada_response", "")
    manual = state.get("manual_response", "")
    
    # Build input for LLM
    context = f"User Question: {question}\n\n"
    
    if scada:
        context += f"SCADA Data:\n{scada}\n\n"
    
    if manual:
        context += f"Manual Content:\n{manual}\n\n"
    
    # Simple prompt for clean synthesis
    prompt = f"""{context}

Create a clear, concise diagnostic summary. Keep it professional and easy to read.
Format:
🔧 DIAGNOSTIC SUMMARY
Question: [restate question]
[2-3 key findings]
[actionable recommendations if any]

Keep it under 150 words and focus on what matters most."""

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama3-8b-8192",
                "messages": [
                    {"role": "system", "content": "You are a concise industrial diagnostics assistant. Always provide clear, brief summaries."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2,
                "max_tokens": 300
            }
        )
        
        if response.status_code == 200:
            final = response.json()["choices"][0]["message"]["content"]
        else:
            # Simple fallback
            final = create_simple_fallback(question, scada, manual)
            
    except Exception as e:
        print(f"❌ Synthesis error: {e}")
        final = create_simple_fallback(question, scada, manual)
    
    state["final_answer"] = final.strip()
    return state

def create_simple_fallback(question, scada, manual):
    """Simple fallback when LLM fails"""
    result = f"🔧 DIAGNOSTIC SUMMARY\nQuestion: {question}\n\n"
    
    if scada:
        result += "📊 SCADA: Data retrieved successfully\n"
    if manual:
        result += "📘 Manual: Reference found\n"
    
    result += "\n✅ Information gathered - review details above for specifics."
    return result