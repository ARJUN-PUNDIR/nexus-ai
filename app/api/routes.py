"""
FastAPI Routes for Nexus AI REST API
"""

import os
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.api.schemas import ResearchRequest, ResumeRequest, ResearchResponse, UploadResponse
from app.graph.workflow import graph
from app.services.rag_service import ingest_documents_from_directory
from app.config.settings import LLM_PROVIDER, LLM_MODEL_NAME, EMBEDDING_PROVIDER


router = APIRouter()


@router.get("/health", tags=["System"])
def health_check():
    """Returns platform status and model configuration."""
    return {
        "status": "online",
        "platform": "Nexus AI Research Engine",
        "llm_provider": LLM_PROVIDER,
        "llm_model": LLM_MODEL_NAME,
        "embedding_provider": EMBEDDING_PROVIDER,
    }


def _run_graph_until_complete(initial_input, config):
    """
    Executes graph. If native interrupt occurs, auto-approves for REST API
    unless explicitly resumed via POST /api/research/resume.
    """
    current_stream = graph.stream(initial_input, config=config)

    final_state = {}
    for event in current_stream:
        if "__interrupt__" in event:
            # Auto-approve interrupt for standard non-blocking REST API calls
            resume_payload = {"action": "approve"}
            current_stream = graph.stream(Command(resume=resume_payload), config=config)
            return _run_graph_until_complete(Command(resume=resume_payload), config)

        for node_name, node_output in event.items():
            if isinstance(node_output, dict):
                final_state.update(node_output)

    if not final_state:
        state = graph.get_state(config)
        final_state = state.values if state else {}

    return final_state


@router.post("/api/research", response_model=ResearchResponse, tags=["Research"])
def execute_research(req: ResearchRequest):
    """
    Executes the multi-agent stateful graph research pipeline for a query.
    Retains conversational state across calls using thread_id.
    """
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Research query cannot be empty.")

    config = {"configurable": {"thread_id": req.thread_id}}

    inputs = {
        "research_query": req.query,
        "messages": [HumanMessage(content=req.query)],
    }

    try:
        final_state = _run_graph_until_complete(inputs, config)

        report = final_state.get("report") or {}
        title = report.get("title", req.query)
        content = report.get("content", "No report content generated.")
        search_results = final_state.get("search_results", [])

        return ResearchResponse(
            status="success",
            query=req.query,
            report_title=title,
            content=content,
            sources_count=len(search_results),
        )
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Graph execution failed: {str(err)}")


@router.post("/api/research/resume", response_model=ResearchResponse, tags=["Research"])
def resume_research(req: ResumeRequest):
    """
    Resumes an interrupted research workflow using a user decision (approve, edit, or cancel).
    """
    config = {"configurable": {"thread_id": req.thread_id}}

    response_payload = {
        "action": req.action,
        "queries": req.custom_queries,
    }

    try:
        final_state = _run_graph_until_complete(Command(resume=response_payload), config)

        report = final_state.get("report") or {}
        title = report.get("title", "Resumed Research")
        content = report.get("content", "No report content generated.")
        search_results = final_state.get("search_results", [])

        return ResearchResponse(
            status="success",
            query=title,
            report_title=title,
            content=content,
            sources_count=len(search_results),
        )
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Graph resume failed: {str(err)}")


@router.post("/api/upload", response_model=UploadResponse, tags=["Document RAG"])
async def upload_document(file: UploadFile = File(...)):
    """
    Uploads a document (PDF, CSV, Word, TXT) to data/ and ingests it into FAISS vector store.
    """
    data_dir = Path("data")
    data_dir.mkdir(parents=True, exist_ok=True)

    file_path = data_dir / file.filename

    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        chunks_count = ingest_documents_from_directory("data")

        return UploadResponse(
            status="success",
            filename=file.filename,
            chunks_ingested=chunks_count,
        )
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(err)}")
