import json
import ollama
from dataclasses import dataclass, field
from typing import List, Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from .interview_state import InterviewState


@dataclass
class EvaluationResult:
    """Result of evaluating a candidate's response."""
    
    # General
    confidence: float
    candidate_stuck: bool
    answered_last_question: bool
    reasoning_quality: float
    
    # Understanding
    understands_problem: bool
    asked_good_clarifications: bool
    
    # Approach
    approach_correct: bool
    approach_complete: bool
    discussed_complexity: bool
    
    # Coding
    implementation_complete: bool
    implementation_correct: bool
    code_quality_good: bool
    
    # Testing
    tested_solution: bool
    discussed_edge_cases: bool
    
    # Feedback
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    missing_topics: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)


EVALUATION_SCHEMA = """
{
    "confidence": float,
    "candidate_stuck": bool,
    "answered_last_question": bool,
    "reasoning_quality": float,
    "understands_problem": bool,
    "asked_good_clarifications": bool,
    "approach_correct": bool,
    "approach_complete": bool,
    "discussed_complexity": bool,
    "implementation_complete": bool,
    "implementation_correct": bool,
    "code_quality_good": bool,
    "tested_solution": bool,
    "discussed_edge_cases": bool,
    "strengths": [],
    "weaknesses": [],
    "missing_topics": [],
    "notes": []
}"""


def evaluator_system_prompt() -> str:
    """System prompt for the evaluation AI."""
    return """You are evaluating a candidate's interview progress.

You are NOT the interviewer.
You never generate questions.
You only analyze the latest response.

Your job is to determine:
- Did they answer the interviewer's last question?
- Do they understand the problem?
- Is their algorithm correct?
- Is the explanation complete?
- Are they stuck?
- Is anything important missing?

Return ONLY valid JSON."""


class Evaluator:
    """Evaluates candidate responses during the interview."""
    
    def __init__(self, model: str = "qwen2.5-coder:14b"):
        """Initialize the evaluator with a specific model."""
        self.model = model
    
    def evaluate(self, state: InterviewState, candidate_reply: str) -> EvaluationResult:
        """
        Evaluate the candidate's response.
        
        Args:
            state: Current interview state
            candidate_reply: The candidate's response
            
        Returns:
            EvaluationResult with analysis of the response
        """
        try:
            prompt = self._build_prompt(state, candidate_reply)
            system_prompt = evaluator_system_prompt()
            
            response = ollama.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            
            response_text = response['message']['content']
            data = self._parse_response(response_text)
            
            return EvaluationResult(**data)
            
        except Exception as e:
            # Return a fallback evaluation on error
            return EvaluationResult(
                confidence=0.0,
                candidate_stuck=True,
                answered_last_question=False,
                reasoning_quality=0.0,
                understands_problem=False,
                asked_good_clarifications=False,
                approach_correct=False,
                approach_complete=False,
                discussed_complexity=False,
                implementation_complete=False,
                implementation_correct=False,
                code_quality_good=False,
                tested_solution=False,
                discussed_edge_cases=False,
                notes=[f"Evaluation error: {str(e)}"]
            )
    
    def _build_prompt(self, state: InterviewState, candidate_reply: str) -> str:
        """Build the evaluation prompt."""
        return f"""Current Stage:
{state.stage}

Problem:
{state.problem.description}

Last Interviewer Message:
{state.last_interviewer_message}

Current Objective:
{state.current_objective}

Recent Conversation:
{state.recent_turns}

Candidate Response:
{candidate_reply}

Return JSON matching EXACTLY this schema:

{EVALUATION_SCHEMA}"""
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse the JSON response from the AI."""
        try:
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            json_str = response_text[start_idx:end_idx]
            return json.loads(json_str)
        except Exception:
            # Fallback if JSON parsing fails
            return {
                "confidence": 0.0,
                "candidate_stuck": True,
                "answered_last_question": False,
                "reasoning_quality": 0.0,
                "understands_problem": False,
                "asked_good_clarifications": False,
                "approach_correct": False,
                "approach_complete": False,
                "discussed_complexity": False,
                "implementation_complete": False,
                "implementation_correct": False,
                "code_quality_good": False,
                "tested_solution": False,
                "discussed_edge_cases": False,
                "notes": ["Failed to parse evaluation response"]
            }

