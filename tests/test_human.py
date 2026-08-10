"""
Unit tests for Native LangGraph Human Plan Approval Node
"""

from unittest.mock import patch
from app.nodes.human_nodes import plan_approval_node


@patch("app.nodes.human_nodes.interrupt", return_value="y")
def test_plan_approval_approve(mock_interrupt):
    state = {
        "research_query": "Test Topic",
        "search_queries": ["query 1", "query 2"],
    }
    res = plan_approval_node(state)
    assert res["search_queries"] == ["query 1", "query 2"]


@patch("app.nodes.human_nodes.interrupt", return_value="n")
def test_plan_approval_cancel(mock_interrupt):
    state = {
        "research_query": "Test Topic",
        "search_queries": ["query 1", "query 2"],
    }
    res = plan_approval_node(state)
    assert res["search_queries"] == []


@patch("app.nodes.human_nodes.interrupt", return_value={"action": "edit", "queries": ["custom 1", "custom 2"]})
def test_plan_approval_edit(mock_interrupt):
    state = {
        "research_query": "Test Topic",
        "search_queries": ["query 1", "query 2"],
    }
    res = plan_approval_node(state)
    assert res["search_queries"] == ["custom 1", "custom 2"]
