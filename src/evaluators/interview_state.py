from dataclasses import dataclass, field
from collections import deque
from typing import List, Dict, Any, Optional, TYPE_CHECKING

from .interview_stage import InterviewStage

if TYPE_CHECKING:
    from .evaluator import EvaluationResult


@dataclass
class InterviewState:
    """Represents the current state of an interview session."""
    
    stage: InterviewStage
    topic: str

    problem: Problem

    exchanges: int = 0
    last_interviewer_message: str = ""
    interviewer_satisfied: bool = False
    candidate_is_stuck: bool = False
    current_feedback: Dict[str, Any] = field(default_factory=dict)
    skill_scores: Dict[str, float] = field(default_factory=dict)
    mistakes: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    
    # Short-term memory
    recent_turns: deque = field(default_factory=lambda: deque(maxlen=6))
    
    # Evaluator memory
    last_evaluation: Optional["EvaluationResult"] = None
    
    # Current objective for the candidate
    current_objective: str = ""


@dataclass
class Problem:
    """Represents a coding problem for the interview."""
    
    title: str
    description: str
    examples: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    function_signature: str = ""
    topic: str = ""