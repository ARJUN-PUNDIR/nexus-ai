"""
FastAPI Request & Response Schemas for Nexus AI API
"""

from typing import Any, Optional
from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    """API Request model for starting a research workflow."""

    query: str = Field(
        ...,
        description="The research query, question, or document command.",
        json_schema_extra={"example": "Quantum Computing Cybersecurity Trends 2026"},
    )
    thread_id: str = Field(
        default="user_default",
        description="Stateful thread ID for persistent conversation memory.",
        json_schema_extra={"example": "arjun_session_1"},
    )


class ResumeRequest(BaseModel):
    """API Request model for resuming an interrupted workflow."""

    thread_id: str = Field(..., description="Stateful thread ID to resume.")
    action: str = Field(default="approve", description="Action: 'approve', 'edit', or 'cancel'.")
    custom_queries: list[str] = Field(default=[], description="Custom sub-queries if action is 'edit'.")


class ResearchResponse(BaseModel):
    """API Response model returned after research synthesis."""

    status: str = Field(
        default="success", description="Status of the research workflow."
    )
    query: str = Field(description="Original user query.")
    report_title: str = Field(description="Title of the research report.")
    content: str = Field(description="Synthesized markdown report content.")
    sources_count: int = Field(
        default=0, description="Total search and document sources used."
    )


class UploadResponse(BaseModel):
    """API Response model returned after file upload & vector ingestion."""

    status: str = Field(default="success", description="Upload status.")
    filename: str = Field(description="Name of the uploaded document.")
    chunks_ingested: int = Field(
        description="Number of vector chunks created & stored in FAISS."
    )
