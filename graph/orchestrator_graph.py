import os
import requests
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from graph.shared_types import AgentState
from graph.synthesizer_node import synthesize
from scada.scada_query_tool import query_scada
from manual.manual_search_tool import ManualSearchTool
from langchain_core.runnables import RunnableLambda

# Load environment variables
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Load tools
manual_tool = ManualSearchTool()

def call_scada_tool(state: AgentState) -> AgentState:
    print("🔧 Executing SCADA tool...")
    result = query_scada(state["user_question"])
    state["scada_response"] = result
    return state

def call_manual_tool(state: AgentState) -> AgentState:
    print("📖 Executing Manual tool...")
    results = manual_tool.search(state["user_question"], top_k=3)
    summaries = [f"- {r['content']}" for r in results]
    state["manual_response"] = "\n".join(summaries)
    return state

def call_both_tools(state: AgentState) -> AgentState:
    """Execute both tools in sequence for comprehensive answers"""
    print("🔧📖 Executing both SCADA and Manual tools...")
    
    # Run SCADA tool
    scada_result = query_scada(state["user_question"])
    state["scada_response"] = scada_result
    
    # Run Manual tool
    results = manual_tool.search(state["user_question"], top_k=3)
    summaries = [f"- {r['content']}" for r in results]
    state["manual_response"] = "\n".join(summaries)
    
    return state

def llm_based_router(state: AgentState) -> AgentState:
    """Use Groq LLM to intelligently classify the query"""
    query = state["user_question"]
    
    prompt = f"""You are an industrial diagnostics routing assistant. Classify this query into exactly one category:

Query: "{query}"

Categories:
- SCADA_ONLY: Questions about real-time sensor data, current measurements, numerical values, trends, alerts, or system status (pressure, temperature, RPM, vibration, load, power, etc.)
- MANUAL_ONLY: Questions about procedures, troubleshooting steps, safety protocols, maintenance instructions, documentation, or "how-to" guidance
- BOTH: Complex diagnostic questions that need both current sensor data AND procedural guidance to fully answer
- UNCLEAR: Very vague, greeting, or off-topic questions that don't relate to industrial diagnostics

Examples:
- "What is the current pressure?" → SCADA_ONLY
- "How do I troubleshoot a pump failure?" → MANUAL_ONLY  
- "Why is the pressure high and how do I fix it?" → BOTH
- "Hello" → UNCLEAR

Respond with ONLY the category name (SCADA_ONLY, MANUAL_ONLY, BOTH, or UNCLEAR)."""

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
                    {"role": "system", "content": "You are a precise classification assistant. Always respond with exactly one of the specified categories."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1,  # Low temperature for consistent classification
                "max_tokens": 50
            }
        )
        
        if response.status_code == 200:
            classification = response.json()["choices"][0]["message"]["content"].strip().upper()
            print(f"🤖 LLM Router: '{query}' → {classification}")
            
            # Validate the response
            valid_routes = ["SCADA_ONLY", "MANUAL_ONLY", "BOTH", "UNCLEAR"]
            if classification in valid_routes:
                state["route"] = classification
            else:
                print(f"⚠️ Invalid LLM response: {classification}, defaulting to BOTH")
                state["route"] = "BOTH"
        else:
            print(f"❌ Groq API error: {response.status_code}, defaulting to BOTH")
            state["route"] = "BOTH"
            
    except Exception as e:
        print(f"❌ Router error: {str(e)}, defaulting to BOTH")
        state["route"] = "BOTH"
    
    return state

def route_based_on_llm(state: AgentState) -> str:
    """Route to appropriate tool based on LLM classification"""
    route = state.get("route", "BOTH")
    
    if route == "SCADA_ONLY":
        return "scada_tool"
    elif route == "MANUAL_ONLY":
        return "manual_tool"
    elif route == "BOTH":
        return "both_tools"
    else:  # UNCLEAR
        return "manual_tool"  # Default to manual for unclear queries

def build_graph():
    """Build the LLM-powered orchestrator graph"""
    builder = StateGraph(AgentState)

    # Add all nodes
    builder.add_node("llm_router", RunnableLambda(llm_based_router))
    builder.add_node("scada_tool", RunnableLambda(call_scada_tool))
    builder.add_node("manual_tool", RunnableLambda(call_manual_tool))
    builder.add_node("both_tools", RunnableLambda(call_both_tools))
    builder.add_node("synthesizer", RunnableLambda(synthesize))

    # Entry point: LLM router
    builder.set_entry_point("llm_router")
    
    # Route based on LLM classification
    builder.add_conditional_edges("llm_router", route_based_on_llm)

    # All paths lead to synthesizer
    builder.add_edge("scada_tool", "synthesizer")
    builder.add_edge("manual_tool", "synthesizer")
    builder.add_edge("both_tools", "synthesizer")
    builder.add_edge("synthesizer", END)

    return builder.compile()