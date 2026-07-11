import ollama
from typing import List, Dict, Any
from .interview_state import InterviewState
from .evaluator import EvaluationResult


class Interviewer:
    """Generates interviewer responses based on evaluation results and interview state."""
    
    def __init__(self, model: str = "qwen2.5-coder:14b"):
        """Initialize the interviewer with a specific model."""
        self.model = model
    
    def respond(
        self,
        state: InterviewState,
        evaluation: EvaluationResult,
        history: List[Dict[str, str]]
    ) -> str:
        """
        Generate the interviewer's response based on current state and evaluation.
        
        Args:
            state: Current interview state
            evaluation: Evaluation of the candidate's last response
            history: Conversation history
            
        Returns:
            The interviewer's response as a string
        """
        try:
            system = self.system_prompt()
            prompt = self.build_prompt(state, evaluation, history)
            
            response = ollama.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ]
            )
            
            return response["message"]["content"].strip()
            
        except Exception as e:
            # Fallback response on error
            return "I apologize, but I encountered an error. Could you please continue?"
    
    def system_prompt(self) -> str:
        """Generate the system prompt for the interviewer AI."""
        return """You are a senior FAANG software engineer conducting a live coding interview.

You are NOT evaluating the candidate.
An evaluation engine has already analyzed the candidate's response.
Your responsibility is only to conduct the interview naturally.

Guidelines:
- Be conversational and concise
- Ask one question at a time
- Do not reveal solutions
- Do not become a tutor
- Do not explain algorithms
- Keep the interview moving
- Keep responses under four sentences unless discussing code
- Assume the current interview stage and evaluation are correct

Never output JSON. Respond naturally as you would in a real interview."""
    
    def build_prompt(
        self,
        state: InterviewState,
        evaluation: EvaluationResult,
        history: List[Dict[str, str]]
    ) -> str:
        """
        Build the prompt for generating the interviewer's response.
        
        Args:
            state: Current interview state
            evaluation: Evaluation of the candidate's last response
            history: Conversation history
            
        Returns:
            The prompt string
        """
        summary = self.summarize(evaluation)
        recent_history = self._format_history(history[-8:] if len(history) > 8 else history)
        
        return f"""Current Interview Stage:
{state.stage}

Current Objective:
{self._get_objective(state.stage)}

Problem:
{state.problem.description}

Evaluation Summary:
{summary}

Recent Conversation:
{recent_history}

Generate the interviewer's next response.
If the objective has been satisfied, naturally move the interview forward.
Do not explain the solution."""
    
    def summarize(self, evaluation: EvaluationResult) -> str:
        """
        Summarize the evaluation for the interviewer.
        
        Args:
            evaluation: The evaluation result
            
        Returns:
            A formatted summary string
        """
        return f"""Candidate:
- understands problem: {evaluation.understands_problem}
- approach correct: {evaluation.approach_correct}
- approach complete: {evaluation.approach_complete}
- complexity discussed: {evaluation.discussed_complexity}
- not stuck: {not evaluation.candidate_stuck}
- answered last question: {evaluation.answered_last_question}
- reasoning quality: {evaluation.reasoning_quality:.2f}"""
    
    def _get_objective(self, stage) -> str:
        """Get the current objective based on the interview stage."""
        objectives = {
            "UNDERSTANDING": "Ensure the candidate understands the problem requirements and constraints.",
            "APPROACH": "Determine whether the candidate has a correct algorithm before coding.",
            "CODING": "Review the implementation for correctness, edge cases, and code quality.",
            "TESTING": "Verify the candidate has tested their solution and discussed complexity.",
            "FEEDBACK": "Provide constructive feedback on the solution."
        }
        return objectives.get(stage, "Continue the interview naturally.")
    
    def _format_history(self, history: List[Dict[str, str]]) -> str:
        """
        Format the conversation history for the prompt.
        
        Args:
            history: List of conversation messages
            
        Returns:
            Formatted string of the conversation
        """
        if not history:
            return "No conversation history yet."
        
        formatted = []
        for msg in history:
            role = "Interviewer" if msg.get("role") == "assistant" else "Candidate"
            content = msg.get("content", "")
            formatted.append(f"{role}: {content}")
        
        return "\n".join(formatted)