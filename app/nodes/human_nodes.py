"""
Native LangGraph Human-in-the-Loop Approval Node for Nexus AI
Uses LangGraph's native interrupt() mechanism to suspend graph state.
"""

from typing import Any
from langgraph.types import interrupt
from app.graph.state import AgentState


def plan_approval_node(state: AgentState) -> dict[str, Any]:
    """
    Node: Human Plan Approval (Native LangGraph Interrupt)
    Suspends graph execution and passes proposed sub-queries to caller (CLI or API).
    Resumes when caller supplies Command(resume=user_response).
    """
    query = state.get("research_query", "")
    search_queries = state.get("search_queries", [])

    print(f"\n🛑 [NODE: HumanPlanApproval] Proposed Research Plan for '{query}':")
    for idx, sq in enumerate(search_queries, start=1):
        print(f"   ├─ Sub-query {idx}: '{sq}'")

    # Native LangGraph Interrupt: Graph suspends here and saves checkpoint
    payload = {
        "action": "plan_approval",
        "query": query,
        "search_queries": search_queries,
    }

    # Interrupt returns the resume value supplied via Command(resume=...)
    user_response = interrupt(payload)

    # Process response structure
    if isinstance(user_response, dict):
        action = user_response.get("action", "approve").lower().strip()
        custom_queries = user_response.get("queries") or user_response.get("custom_queries") or []
    elif isinstance(user_response, str):
        action = user_response.strip().lower()
        custom_queries = []
    else:
        action = "approve"
        custom_queries = []

    # 1. Edit Action
    if action in ["e", "edit"]:
        if not custom_queries:
            # Fallback for interactive CLI if queries dictionary wasn't pre-filled
            try:
                raw_edit = input("✏️ Enter custom sub-queries (separated by commas): ").strip()
                custom_queries = [q.strip() for q in raw_edit.split(",") if len(q.strip()) > 2]
            except Exception:
                custom_queries = search_queries

        edited_queries = custom_queries if custom_queries else search_queries
        print(f"   └─ ✏️ Plan EDITED by user: {edited_queries}")
        return {"search_queries": edited_queries}

    # 2. Cancel Action
    elif action in ["n", "cancel"]:
        print("   └─ ❌ Plan CANCELLED by user. Proceeding to direct synthesis.")
        return {"search_queries": []}

    # 3. Approve Action
    else:
        print("   └─ ✅ Plan APPROVED by user.")
        return {"search_queries": search_queries}


def route_human_approval(state: AgentState) -> str:
    """
    Conditional Edge: Routes to Searcher Node if queries exist,
    or directly to Writer Node if user cancelled the search plan.
    """
    search_queries = state.get("search_queries", [])
    if search_queries:
        return "searcher"
    return "writer"
