"""
Research Manager for Nexus AI
Orchestrates LangGraph execution, native interrupts, and tracks step-by-step node outputs.
"""

from typing import Any
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.graph.workflow import graph
from app.services.report_service import save_report


class ResearchManager:
    """
    Manages stateful research workflows executed via LangGraph.
    """

    def __init__(self, thread_id: str = "user_1"):
        self.thread_id = thread_id

    def run(self, query: str) -> str:
        """
        Executes the LangGraph multi-node research pipeline with native interrupt support.
        """
        config = {
            "configurable": {
                "thread_id": self.thread_id,
            }
        }

        initial_state = {
            "messages": [HumanMessage(content=query)],
            "research_query": query,
            "search_queries": [query],
            "search_results": [],
            "report": None,
        }

        print("\n" + "=" * 65)
        print(f"🚀 Starting Research Workflow for: '{query}'")
        print("=" * 65)

        final_report_content = ""

        def process_stream_events(stream_generator):
            nonlocal final_report_content
            for event in stream_generator:
                if "__interrupt__" in event:
                    interrupt_info = event["__interrupt__"][0]
                    payload = getattr(interrupt_info, "value", {})

                    proposed_queries = payload.get("search_queries", [])
                    print("\n🛑 [HUMAN-IN-THE-LOOP INTERRUPT]")
                    print("Review Proposed Sub-queries:")
                    for idx, sq in enumerate(proposed_queries, start=1):
                        print(f"   ├─ Sub-query {idx}: '{sq}'")

                    try:
                        user_choice = input("\n👉 Approve plan? [y = Yes / e = Edit / n = Cancel]: ").strip()
                    except (EOFError, KeyboardInterrupt):
                        user_choice = "y"

                    if user_choice.lower() in ["e", "edit"]:
                        try:
                            custom_raw = input("✏️ Enter custom sub-queries (separated by commas): ").strip()
                            custom_queries = [q.strip() for q in custom_raw.split(",") if len(q.strip()) > 2]
                        except Exception:
                            custom_queries = proposed_queries
                        response_payload = {"action": "edit", "queries": custom_queries}
                    elif user_choice.lower() in ["n", "cancel"]:
                        response_payload = {"action": "cancel"}
                    else:
                        response_payload = {"action": "approve"}

                    # Resume graph execution using native LangGraph Command(resume=...)
                    process_stream_events(graph.stream(Command(resume=response_payload), config=config))
                    break

                for node_name, node_output in event.items():
                    print(f"\n📌 Node Completed: [{node_name.upper()}]")
                    if isinstance(node_output, dict):
                        if "search_results" in node_output:
                            print(f"   └─ Data Output: {len(node_output['search_results'])} search result items generated.")
                        if "report" in node_output and node_output["report"]:
                            final_report_content = node_output["report"].get("content", "")
                            print(f"   └─ Data Output: Research report content generated successfully ({len(final_report_content)} bytes).")

        process_stream_events(graph.stream(initial_state, config=config))

        # Save Markdown report
        if final_report_content:
            try:
                saved_path = save_report(final_report_content, query)
                print(f"\n💾 Saved Report to: {saved_path}")
            except Exception as e:
                print(f"\n⚠️ Could not auto-save report: {e}")

        return final_report_content