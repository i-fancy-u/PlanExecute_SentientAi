# graph/shared_types.py
from typing import TypedDict, Optional

class AgentState(TypedDict):
    user_question: str
    scada_response: Optional[str]
    manual_response: Optional[str]
    final_answer: Optional[str]
    route: Optional[str]  