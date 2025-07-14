import os
from graph.orchestrator_graph import build_graph
from graph.shared_types import AgentState
from scada.generate_scada_db import generate_database
from manual.create_vector_store import VectorStoreManager

def ensure_data_ready():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # SCADA DB check
    db_path = os.path.join(base_dir, "data", "scada_data.db")
    if not os.path.exists(db_path):
        print("🛠 Generating SCADA database...")
        generate_database()

    # Vector store check
    vector_store_path = os.path.join(base_dir, "data", "vector_store")
    if not os.path.exists(vector_store_path) or not os.listdir(vector_store_path):
        print("📚 Creating vector store from manuals...")
        manager = VectorStoreManager()
        manager.run_full_pipeline()

def main():
    ensure_data_ready()
    graph = build_graph()
    print("🧠 SentientGrid Agent Started. Type 'exit' to stop.\n")

    while True:
        question = input("🔍 Enter your diagnostic query: ").strip()
        if question.lower() in ["exit", "quit"]:
            print("👋 Goodbye!")
            break

        # Initialize state with ALL required fields including route
        state: AgentState = {
            "user_question": question,
            "scada_response": None,
            "manual_response": None,
            "final_answer": None,
            "route": None,  # ✅ Required for LLM router
        }

        try:
            print(f"🔍 Debug: Starting with question: '{question}'")
            final_state = graph.invoke(state)
            
            # Debug output
            print(f"🔍 Debug: Route chosen = {final_state.get('route', 'Unknown')}")
            print(f"🔍 Debug: SCADA response length = {len(final_state.get('scada_response') or '')}")
            print(f"🔍 Debug: Manual response length = {len(final_state.get('manual_response') or '')}")
            
            print(f"\n✅ Final Answer:\n{final_state['final_answer']}")
                
        except Exception as e:
            print("❌ Error:", str(e))
            # More detailed error info
            import traceback
            print("Full traceback:")
            traceback.print_exc()

if __name__ == "__main__":
    main()