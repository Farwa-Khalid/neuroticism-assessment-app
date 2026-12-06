"""
Step 2 test: can this backend reach the RAG engine?

Run from the backend folder:
    python check_rag.py

It loads the engine and starts one conversation. It does not call Gemini.
"""

from app.rag_bridge import load_engine

engine = load_engine()
print("RAG repository :", engine["root"])

state, question = engine["start_conversation"]()
print("Opening question:", question)
print("State sections  :", sorted(state.keys()))
print("Constructs      :", len(state["constructs"]))
print("\nPASS: the backend can start a RAG conversation.")
