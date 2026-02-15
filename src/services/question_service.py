"""
Question service for managing interview questions
"""

import json
import os
from typing import List, Optional
from ..models.question import Question
from ..config import Config

class QuestionService:
    """Service for managing interview questions"""
    
    def __init__(self):
        self.questions_file = os.path.join(Config.DATA_FOLDER, 'questions.json')
    
    def load_questions(self) -> List[Question]:
        """Load questions from JSON file"""
        try:
            with open(self.questions_file, 'r') as f:
                data = json.load(f)
                return [Question.from_dict(q) for q in data['questions']]
        except FileNotFoundError:
            return []
    
    def save_questions(self, questions: List[Question]) -> None:
        """Save questions to JSON file"""
        data = {
            'questions': [q.to_dict() for q in questions]
        }
        os.makedirs(os.path.dirname(self.questions_file), exist_ok=True)
        with open(self.questions_file, 'w') as f:
            json.dump(data, f, indent=4)
    
    def get_next_question(self) -> Optional[Question]:
        """Get the next unused question"""
        questions = self.load_questions()
        
        for question in questions:
            if not question.used:
                question.used = True
                self.save_questions(questions)
                return question
        
        return None  # All questions have been used
    
    def reset_questions(self) -> None:
        """Reset all questions to unused"""
        questions = self.load_questions()
        for question in questions:
            question.used = False
        self.save_questions(questions)
