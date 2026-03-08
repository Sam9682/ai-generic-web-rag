"""Shared utilities and models for RAG application services."""

from .models import (
    Document,
    TextChunk,
    Conversation,
    Message,
    Source,
    IngestionJob,
)
from .database import DatabaseManager, get_db_manager, init_db, get_session
from .config import Settings, get_settings
from .vector_search_service import VectorSearchService
from .llm_guard_service import LLMGuardService

# Import ORM models
from .orm_models import (
    Base,
    Document as DocumentORM,
    TextChunk as TextChunkORM,
    Conversation as ConversationORM,
    Message as MessageORM,
    IngestionJob as IngestionJobORM,
)

__all__ = [
    "Document",
    "TextChunk",
    "Conversation",
    "Message",
    "Source",
    "IngestionJob",
    "DatabaseManager",
    "get_db_manager",
    "init_db",
    "get_session",
    "Settings",
    "get_settings",
    "VectorSearchService",
    "LLMGuardService",
    # ORM models
    "Base",
    "DocumentORM",
    "TextChunkORM",
    "ConversationORM",
    "MessageORM",
    "IngestionJobORM",
]
