"""RAG Assistant APIs: chunk/embed indexing into pgvector, semantic chat, and conversation history."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.chat_summary import ChatHistory
from app.models.document import Document
from app.models.intelligence import DocumentChunk
from app.models.medical import MedicalParameter
from app.models.user import User
from app.schemas.common import MessageResponse
from app.services.audit import log_audit_event
from ml_engine.embeddings.embedder import EmbeddingEngine, chunk_document_pages
from ml_engine.rag.assistant import synthesize_grounded_answer


router = APIRouter(prefix="/assistant", tags=["RAG Assistant"])
embedder = EmbeddingEngine()


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1500)
    session_id: str | None = Field(default=None, max_length=64)
    language: str = Field(default="en", pattern="^(en|hi)$")
    top_k: int = Field(default=5, ge=1, le=12)


class IndexResponse(BaseModel):
    document_id: uuid.UUID
    chunks_indexed: int
    embedding_model: str
    embedding_dim: int


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    language: str
    grounded: bool
    sources: list[dict[str, Any]]
    general_knowledge: list[dict[str, Any]]


@router.post("/index/{document_id}", response_model=IndexResponse)
def index_document_for_rag(
    document_id: uuid.UUID,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IndexResponse:
    """Chunk OCR text, generate embeddings, and store them in Neon pgvector."""
    doc = db.execute(
        select(Document)
        .options(selectinload(Document.ocr_results))
        .where(Document.id == document_id, Document.user_id == current_user.id)
    ).scalar_one_or_none()
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    if not doc.ocr_results:
        raise HTTPException(status_code=400, detail="Run OCR analysis before indexing for RAG.")

    pages = [(p.page_number, p.raw_text) for p in sorted(doc.ocr_results, key=lambda x: x.page_number)]
    chunks = chunk_document_pages(pages)
    if not chunks:
        raise HTTPException(status_code=400, detail="Document has no extracted text to index.")

    vectors, model_used, dim = embedder.embed_texts([c.content for c in chunks])

    # Idempotent re-index
    db.execute(
        delete(DocumentChunk).where(
            DocumentChunk.document_id == doc.id,
            DocumentChunk.user_id == current_user.id,
        )
    )
    db.flush()

    for chunk, vec in zip(chunks, vectors):
        db.add(
            DocumentChunk(
                user_id=current_user.id,
                document_id=doc.id,
                page_number=chunk.page_number,
                chunk_index=chunk.chunk_index,
                content=chunk.content,
                metadata_json={"filename": doc.original_filename, "category": doc.category, **chunk.metadata},
                embedding_model=model_used,
                embedding_dim=dim,
                embedding=vec,
            )
        )

    log_audit_event(
        db,
        action="assistant.index_document",
        user_id=current_user.id,
        resource_type="document",
        resource_id=str(doc.id),
        ip_address=request.client.host if request.client else None,
        details={"chunks": len(chunks), "embedding_model": model_used, "dim": dim},
    )
    db.commit()

    return IndexResponse(
        document_id=doc.id,
        chunks_indexed=len(chunks),
        embedding_model=model_used,
        embedding_dim=dim,
    )


@router.post("/chat", response_model=ChatResponse)
def chat_with_assistant(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChatResponse:
    """Answer user questions using strictly user-scoped pgvector retrieval + structured parameters."""
    session_id = payload.session_id or uuid.uuid4().hex
    q_vecs, q_model, q_dim = embedder.embed_texts([payload.question])
    q_vec = q_vecs[0]

    # Strict user-level + matching-dimension pgvector cosine distance search
    distance_col = DocumentChunk.embedding.cosine_distance(q_vec).label("distance")
    stmt = (
        select(DocumentChunk, Document.original_filename, distance_col)
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(
            DocumentChunk.user_id == current_user.id,
            Document.user_id == current_user.id,
            DocumentChunk.embedding.is_not(None),
            DocumentChunk.embedding_dim == q_dim,
            DocumentChunk.embedding_model == q_model,
        )
        .order_by(distance_col.asc())
        .limit(payload.top_k)
    )
    rows = db.execute(stmt).all()

    retrieved: list[dict[str, Any]] = []
    for chunk, filename, dist in rows:
        sim = round(max(0.0, 1.0 - float(dist)), 4) if dist is not None else 0.0
        retrieved.append(
            {
                "document_id": str(chunk.document_id),
                "filename": filename,
                "page_number": chunk.page_number,
                "content": chunk.content,
                "similarity": sim,
            }
        )

    # Also gather user's structured parameters for exact lab-value grounding
    param_rows = db.execute(
        select(MedicalParameter, Document.original_filename, Document.report_date)
        .join(Document, Document.id == MedicalParameter.document_id)
        .where(MedicalParameter.user_id == current_user.id)
        .order_by(Document.report_date.desc().nulls_last(), MedicalParameter.created_at.desc())
        .limit(100)
    ).all()
    structured_params = [
        {
            "normalized_name": p.normalized_name or p.raw_test_name,
            "raw_value": p.raw_value,
            "normalized_unit": p.normalized_unit,
            "raw_reference_range": p.raw_reference_range,
            "validation_status": p.validation_status,
            "source_page": p.source_page,
            "filename": fname,
            "report_date": rdate.isoformat() if rdate else None,
        }
        for p, fname, rdate in param_rows
    ]

    result = synthesize_grounded_answer(
        question=payload.question,
        retrieved_chunks=retrieved,
        structured_params=structured_params,
        language=payload.language,
    )

    # Save conversation history
    db.add(
        ChatHistory(
            user_id=current_user.id,
            session_id=session_id,
            role="user",
            message=payload.question,
            language=payload.language,
            sources_json=[],
        )
    )
    db.add(
        ChatHistory(
            user_id=current_user.id,
            session_id=session_id,
            role="assistant",
            message=result["answer"],
            language=payload.language,
            sources_json=result["sources"],
        )
    )
    db.commit()

    return ChatResponse(
        session_id=session_id,
        answer=result["answer"],
        language=payload.language,
        grounded=result["grounded"],
        sources=result["sources"],
        general_knowledge=result["general_knowledge"],
    )


@router.get("/history")
def get_chat_history(
    session_id: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    filters = [ChatHistory.user_id == current_user.id]
    if session_id:
        filters.append(ChatHistory.session_id == session_id)
    rows = (
        db.execute(
            select(ChatHistory)
            .where(*filters)
            .order_by(ChatHistory.created_at.asc())
            .limit(limit)
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": str(r.id),
            "session_id": r.session_id,
            "role": r.role,
            "message": r.message,
            "language": r.language,
            "sources": r.sources_json,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.delete("/history/{session_id}", response_model=MessageResponse)
def delete_chat_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    db.execute(
        delete(ChatHistory).where(
            ChatHistory.user_id == current_user.id,
            ChatHistory.session_id == session_id,
        )
    )
    db.commit()
    return MessageResponse(message="Conversation deleted successfully.")
