from enum import Enum, auto
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from .interview_state import InterviewState
from .evaluator import EvaluationResult


class InterviewStage(Enum):
    """Enum representing the different stages of an interview."""
    UNDERSTANDING = auto()
    APPROACH = auto()
    CODING = auto()
    TESTING = auto()
    FOLLOWUP = auto()
    WRAPUP = auto()


class InterviewStateMachine:
    """Manages state transitions during the interview process."""
    
    def update(self, state: "InterviewState", evaluation: EvaluationResult) -> None:
        """
        Updates the interview state based on the evaluator's output.
        
        Args:
            state: Current interview state
            evaluation: Evaluation of the candidate's response
        """
        stage = state.stage
        
        if stage == InterviewStage.UNDERSTANDING:
            self._update_understanding(state, evaluation)
        elif stage == InterviewStage.APPROACH:
            self._update_approach(state, evaluation)
        elif stage == InterviewStage.CODING:
            self._update_coding(state, evaluation)
        elif stage == InterviewStage.TESTING:
            self._update_testing(state, evaluation)
        elif stage == InterviewStage.FOLLOWUP:
            self._update_followup(state, evaluation)
        elif stage == InterviewStage.WRAPUP:
            self._update_wrapup(state, evaluation)
    
    def _update_understanding(self, state: "InterviewState", evaluation: EvaluationResult) -> None:
        """Update state from UNDERSTANDING to APPROACH if candidate understands problem."""
        if evaluation.understands_problem:
            state.stage = InterviewStage.APPROACH
    
    def _update_approach(self, state: "InterviewState", evaluation: EvaluationResult) -> None:
        """Update state from APPROACH to CODING if approach is complete and correct."""
        if (
            evaluation.approach_correct
            and evaluation.approach_complete
            and evaluation.discussed_complexity
        ):
            state.stage = InterviewStage.CODING
    
    def _update_coding(self, state: "InterviewState", evaluation: EvaluationResult) -> None:
        """Update state from CODING to TESTING if implementation is complete and correct."""
        if (
            evaluation.implementation_complete
            and evaluation.implementation_correct
        ):
            state.stage = InterviewStage.TESTING
    
    def _update_testing(self, state: "InterviewState", evaluation: EvaluationResult) -> None:
        """Update state from TESTING to FOLLOWUP if solution has been tested."""
        if evaluation.tested_solution and evaluation.discussed_edge_cases:
            state.stage = InterviewStage.FOLLOWUP
    
    def _update_followup(self, state: "InterviewState", evaluation: EvaluationResult) -> None:
        """Update state from FOLLOWUP to WRAPUP if ready to conclude."""
        if (
            evaluation.implementation_correct
            and evaluation.tested_solution
        ):
            state.stage = InterviewStage.WRAPUP
    
    def _update_wrapup(self, state: "InterviewState", evaluation: EvaluationResult) -> None:
        """Handle WRAPUP stage - interview is complete."""
        # Stay in WRAPUP stage, interview is complete
        pass