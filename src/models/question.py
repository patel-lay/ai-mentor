"""
Question model for AI Mentor
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass

@dataclass
class Question:
    """Represents an interview question"""
    id: str
    category: str
    question: str
    difficulty: str
    used: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'category': self.category,
            'question': self.question,
            'difficulty': self.difficulty,
            'used': self.used
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Question':
        """Create from dictionary"""
        return cls(
            id=data['id'],
            category=data['category'],
            question=data['question'],
            difficulty=data['difficulty'],
            used=data.get('used', False)
        )
