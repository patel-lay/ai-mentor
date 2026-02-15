"""
Tests for AI Evaluator
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from evaluators.ai_evaluator import AIEvaluator

def test_mock_evaluation():
    """Test mock evaluation functionality"""
    evaluator = AIEvaluator()
    
    question = "Tell me about a time when you led a team."
    transcription = "I led a team of five developers on a challenging project."
    category = "leadership"
    
    result = evaluator.evaluate_answer(question, transcription, category)
    
    assert 'scores' in result
    assert 'strengths' in result
    assert 'weaknesses' in result
    assert 'suggestions' in result
    assert isinstance(result['scores'], dict)
    assert isinstance(result['strengths'], list)
    assert isinstance(result['weaknesses'], list)
    assert isinstance(result['suggestions'], list)
    
    print("✅ Mock evaluation test passed")

if __name__ == '__main__':
    test_mock_evaluation()
