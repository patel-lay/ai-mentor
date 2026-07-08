import ollama
import json
import os
from typing import Dict, List, Any

class BehavioralAgent:
    def __init__(self, model_name="llama3.2"):
        """Initialize the behavioral agent with Ollama"""
        self.model_name = model_name
        # You can specify different models like "llama3.2", "mistral", "codellama", etc.
        # Make sure the model is pulled in Ollama: ollama pull llama3.2
        
    def evaluate_answer(self, question: str, transcription: str, category: str) -> Dict[str, Any]:
        """
        Evaluate the transcribed answer against the question
        
        Args:
            question: The interview question asked
            transcription: The transcribed answer from the user
            category: The category of the question (leadership, conflict, etc.)
            
        Returns:
            Dictionary with scores, strengths, weaknesses, and suggestions
        """
        
        # For now, using a mock evaluation. Replace with actual Ollama API call
        # return self._mock_evaluation(question, transcription, category)
        
        # Uncomment below for actual Ollama integration:
        try:
            prompt = self._create_evaluation_prompt(question, transcription, category)
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are an expert interview coach evaluating behavioral interview responses."},
                    {"role": "user", "content": prompt}
                ]
            )
            
            evaluation_text = response['message']['content']
            return self._parse_evaluation_response(evaluation_text)
            
        except Exception as e:
            return {
                "scores": {"overall": 0},
                "strengths": ["Unable to process evaluation due to technical issues"],
                "weaknesses": ["Evaluation service temporarily unavailable"],
                "suggestions": ["Please try again later"],
                "explanation": str(e)
            }
    
    def _create_evaluation_prompt(self, question: str, transcription: str, category: str) -> str:
        """Create the prompt for OpenAI evaluation"""
        return f"""
        Please evaluate this behavioral interview answer:

        Question Category: {category}
        Question: {question}
        Answer: {transcription}

        Provide your evaluation in the following JSON format:
        {{
            "scores": {{
                "clarity": 1-10,
                "relevance": 1-10,
                "specificity": 1-10,
                "structure": 1-10,
                "overall": 1-10
            }},
            "strengths": ["list of what went well"],
            "weaknesses": ["list of areas for improvement"],
            "suggestions": ["specific actionable advice"]
        }}

        Focus on:
        - STAR method usage (Situation, Task, Action, Result)
        - Specific examples and metrics
        - Clarity and conciseness
        - Relevance to the question
        - Professional communication
        """
    
    def _parse_evaluation_response(self, response_text: str) -> Dict[str, Any]:
        """Parse the evaluation response from OpenAI"""
        try:
            # Extract JSON from response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            json_str = response_text[start_idx:end_idx]
            return json.loads(json_str)
        except Exception as e:
            return {
                "scores": {"overall": 0},
                "strengths": ["Unable to parse evaluation response"],
                "weaknesses": ["Evaluation parsing failed"],
                "suggestions": ["Please contact support"],
                "explanation": str(e)
            }
    
    def _mock_evaluation(self, question: str, transcription: str, category: str) -> Dict[str, Any]:
        """Mock evaluation for testing without OpenAI API"""
        
        # Simple keyword-based scoring for demo
        transcription_lower = transcription.lower()
        
        # Basic scoring logic
        clarity_score = min(10, 5 + len(transcription.split()) // 20)  # Longer answers get better clarity scores
        relevance_score = 8 if any(word in transcription_lower for word in ['team', 'project', 'work', 'company']) else 6
        specificity_score = 7 if any(word in transcription_lower for word in ['example', 'specific', 'particular']) else 5
        structure_score = 6 if any(word in transcription_lower for word in ['first', 'then', 'finally', 'result']) else 4
        overall = (clarity_score + relevance_score + specificity_score + structure_score) // 4
        
        # Category-specific feedback
        if category == "leadership":
            strengths = ["Demonstrates leadership thinking"] if "lead" in transcription_lower else ["Shows willingness to contribute"]
            weaknesses = ["Could provide more specific leadership examples"] if "example" not in transcription_lower else []
            suggestions = ["Use the STAR method for more structured responses", "Include specific metrics and outcomes"]
        elif category == "conflict":
            strengths = ["Addresses conflict resolution"] if "resolve" in transcription_lower else ["Acknowledges interpersonal dynamics"]
            weaknesses = ["Could be more specific about conflict resolution steps"] if "step" not in transcription_lower else []
            suggestions = ["Focus on constructive resolution approaches", "Highlight learning from the experience"]
        elif category == "failure":
            strengths = ["Shows self-awareness"] if "learn" in transcription_lower else ["Acknowledges mistakes"]
            weaknesses = ["Could elaborate more on lessons learned"] if "lesson" not in transcription_lower else []
            suggestions = ["Emphasize growth and improvement", "Show how failure led to success"]
        else:
            strengths = ["Provides thoughtful response"]
            weaknesses = ["Could be more specific"]
            suggestions = ["Include concrete examples and metrics"]
        
        return {
            "scores": {
                "clarity": clarity_score,
                "relevance": relevance_score,
                "specificity": specificity_score,
                "structure": structure_score,
                "overall": overall
            },
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "explanation": "Mock evaluation for testing purposes"
        }
