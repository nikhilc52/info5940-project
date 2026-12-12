"""Unit 3 local agent orchestration interfaces."""

from .application import (
    AgentApplication,
    ConversationSnapshot,
    build_unit_tool_definitions,
    create_agent_application,
)
from .contracts import ConversationTurnRequest, ConversationTurnResult, QuizGenerationResult
from .ollama_client import OllamaClient, OllamaError
from .orchestrator import ConversationOrchestrator
from .plan_review import PlanEvidenceReviewer
from .quiz_generation import PlacementQuizGenerator
from .tool_registry import FixedToolRegistry, ToolDefinition

__all__ = [
    "AgentApplication", "ConversationSnapshot", "ConversationOrchestrator",
    "ConversationTurnRequest", "ConversationTurnResult", "build_unit_tool_definitions",
    "create_agent_application",
    "FixedToolRegistry", "OllamaClient", "OllamaError", "PlacementQuizGenerator",
    "PlanEvidenceReviewer", "QuizGenerationResult", "ToolDefinition",
]
