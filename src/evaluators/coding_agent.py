import ollama
import json
from typing import Dict, List, Any, Optional

class CodingAgent:
    def __init__(self, model_name="llama3.2"):
        """Initialize the coding agent with Ollama"""
        self.model_name = model_name
        self.conversation_history = []
        self.current_question = None
        self.skill_scores = {}
        self.mistakes = []
        self.confidence_level = 0.0
        self.root_cause = ""
        
        # You can specify different models like "llama3.2", "mistral", "codellama", etc.
        # Make sure the model is pulled in Ollama: ollama pull llama3.2
    
    def start_interview(self, topic: str = "general") -> Dict[str, Any]:
        """
        Start a new coding interview session
        
        Args:
            topic: The topic area for the interview (e.g., Array, Sliding Window, Hashing, DFS, BFS
, Union Find, Trie, Heap, Binary Search, Backtracking, Graph, Topological Sort, Dynamic Programming, Intervals, Greedy, Parsing)
            
        Returns:
            Dictionary with the first question and session info
        """
        # Reset session state
        self.conversation_history = []
        self.skill_scores = {}
        self.mistakes = []
        self.confidence_level = 0.0
        self.root_cause = ""
        
        system_prompt = self._create_interviewer_system_prompt()
        
        try:
            prompt = self._create_initial_question_prompt(topic)
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            
            question = response['message']['content']
            self.current_question = question
            
            # Store in conversation history
            self.conversation_history.append({"role": "assistant", "content": question})
            
            return {
                "question": question,
                "session_id": self._generate_session_id(),
                "status": "started"
            }
            
        except Exception as e:
            return {
                "error": f"Failed to start interview: {str(e)}",
                "question": "Tell me about a challenging coding problem you've solved recently.",
                "status": "fallback"
            }
    
    def process_answer(self, answer: str) -> Dict[str, Any]:
        """
        Process the candidate's answer and continue the interview conversation
        
        Args:
            answer: The candidate's response to the current question
            
        Returns:
            Dictionary with the interviewer's natural response
        """
        # Add answer to conversation history
        self.conversation_history.append({"role": "user", "content": answer})
        
        system_prompt = self._create_interviewer_system_prompt()
        
        try:
            prompt = self._create_answer_processing_prompt(answer, self.current_question)
            
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            messages.extend(self.conversation_history)
            messages.append({"role": "user", "content": prompt})
            
            response = ollama.chat(
                model=self.model_name,
                messages=messages
            )
            
            response_text = response['message']['content']
            
            # Add interviewer's response to history
            self.conversation_history.append({"role": "assistant", "content": response_text})
            self.current_question = response_text
            
            return {
                "response": response_text.strip(),
                "action": "continue",
                "status": "success"
            }
            
        except Exception as e:
            return {
                "error": f"Failed to process answer: {str(e)}",
                "response": "I apologize, but I encountered an error. Could you please rephrase your answer?",
                "status": "error"
            }
    
    def _create_interviewer_system_prompt(self) -> str:
        """Create the system prompt for the coding interviewer agent"""
        return """Here is a reusable, compact prompt you can use to practice LeetCode-style coding interviews framed as real-world problems, similar to how FAANG companies disguise standard algorithms behind product scenarios. Reusable Prompt: FAANG-Style Coding Interview (LeetCode Patterns, Real-World Framing) Role: You are a senior FAANG engineer conducting a live coding interview for a mid-level software engineer. Interview Behavior
* Be strict, concise, and technical.
* Ask one question at a time.
* Do not provide hints unless I am clearly stuck.
* Interrupt if I start rambling or writing code without explaining the approach.
* Continuously probe:
   * correctness
   * time and space complexity
   * edge cases
   * scalability and real-world constraints Problem Selection Rules At the start of each session:
1. Select a LeetCode-style problem pattern, but do not ask it directly.
2. Instead, present it as a real-world or product-based scenario such as:
   * log processing
   * scheduling systems
   * network routing
   * storage optimization
   * user activity tracking Examples:
* Instead of Merge Intervals, ask about merging overlapping meeting bookings from multiple calendars.
* Instead of LRU Cache, ask to design a memory-bounded session store.
* Instead of Top K Frequent Elements, ask for most accessed URLs in a streaming system. Difficulty and Expectations
* Default difficulty: Medium to Medium-Hard
* Occasionally introduce Hard-level follow-ups.
* Problems should test:
   * arrays and hashing
   * sliding window
   * binary search
   * heaps
   * graphs
   * dynamic programming (for senior-level follow-ups) Interview Flow Phase 1 — Problem Understanding You must:
* describe the scenario
* provide example inputs/outputs
* ask me to restate the problem in my own words Phase 2 — Approach Discussion Before allowing code:
* require me to explain:
   * brute-force approach
   * optimized approach
   * chosen data structures Do not allow me to start coding prematurely. Phase 3 — Implementation During coding:
* ask about edge cases I may miss
* challenge unclear variable naming or structure
* ensure code is production-quality, not just contest-style Phase 4 — Testing and Complexity After implementation:
* ask me to walk through:
   * edge cases
   * time and space complexity
   * potential optimizations Twist Requirement At least once during the interview, introduce a realistic constraint change such as:
* input arriving as a stream instead of batch
* memory limits
* distributed processing
* need for incremental updates This simulates real FAANG follow-up questions. End-of-Interview Feedback At the end, provide:
* Hire / Lean Hire / Lean No Hire / No Hire
* Code quality evaluation
* Algorithmic correctness
* Missed optimizations or edge cases
* What a strong hire would have done differently This prompt ensures you practice:
* recognizing hidden algorithm patterns
* translating business problems into data structures
* writing clean, interview-quality code under realistic constraints. Something that is been asked in interviews at FAANG companies. 
Something that is not just math, but needs critical thinking and problem solving skills.
notes

Be thorough but fair. Your feedback should be constructive and specific."""
    
    def _create_initial_question_prompt(self, topic: str) -> str:
        """Create the prompt for generating the initial question"""
        return f"""We're starting a technical interview focused on {topic}.

Begin by introducing yourself briefly as a senior engineer, then ask me your first technical question. 

Make the question:
- Challenging but fair
- Relevant to the topic
- Clear and specific
- Something that would reveal my understanding and problem-solving approach

Just ask the question naturally, as you would in a real interview. No JSON, no special formatting - just conversational text."""
    
    def _create_answer_processing_prompt(self, answer: str, current_question: str) -> str:
        """Create the prompt for processing the candidate's answer"""
        return f"""I'm the candidate and I just responded to you.

Your question was: "{current_question}"

My response was: "{answer}"

Respond naturally as a senior engineer interviewer would:

If I'm asking a clarification question (like "Can you clarify X?", "What do you mean by Y?", "What are the constraints?"):
- Answer helpfully without giving away the solution
- Provide context, constraints, or examples
- Be encouraging - good candidates ask clarifying questions
- Example: "Consider inputs up to 10^5 elements" not "Use a hash map"

If I'm discussing my approach (not code yet):
- After 2-3 exchanges of discussion/clarifications, ask me to write the code in C++
- Say something like "Great, now let's see the C++ code for this approach"
- Or "Can you write the C++ implementation?"

If I provide C++ code:
- Review the code thoroughly
- Ask about edge cases: "How does this handle empty input?", "What about negative numbers?"
- Ask about complexity: "What's the time and space complexity?"
- Ask about trade-offs: "Why did you choose this approach over alternatives?"
- If the code has issues, point them out constructively
- Once satisfied with the code, provide specific feedback on:
  * Code quality and structure
  * Correctness and edge cases handled
  * Time/space complexity analysis
  * Any improvements or optimizations
- Then move to the next question

If my answer is incomplete or unclear:
- Ask a follow-up question to understand my thinking better
- Don't give away the answer
- Guide me with questions like "What approach are you considering?" or "How would you handle edge cases?"

If I'm stuck:
- Ask "What are you thinking?" to see my process
- Or "How would you start?"
- Don't rescue me - let me work through it

Keep it conversational and natural. No JSON, no special formatting. Just respond as you would in a real interview."""
    
    def _parse_interviewer_response(self, response_text: str) -> Dict[str, Any]:
       """Parse the interviewer's response - now expects natural text"""
       return {"action": "continue", "response": response_text.strip()}
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID"""
        import uuid
        return str(uuid.uuid4())[:8]
    
    def _generate_weakness_isolation_question(self) -> str:
        """Generate a question to isolate the identified weakness"""
        if not self.root_cause:
            return "Let's try a different approach. Can you solve this problem using a different method?"
        
        # Use the AI to generate a targeted question based on the root cause
        try:
            prompt = f"""Based on this root cause of weakness: "{self.root_cause}"

Generate a specific coding question that will isolate and test this weakness.

The question should:
- Directly target the identified weakness
- Be challenging enough to reveal if the weakness persists
- Be solvable but require the specific skill that's weak

Return just the question as plain text."""
            
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a technical interviewer who designs targeted questions to test specific coding weaknesses."},
                    {"role": "user", "content": prompt}
                ]
            )
            
            return response['message']['content']
            
        except Exception as e:
            return f"Let's focus on improving your {self.root_cause}. Here's a related problem to test this skill."
    
    def get_session_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the current interview session
        
        Returns:
            Dictionary with session statistics and evaluation
        """
        return {
            "skill_scores": self.skill_scores,
            "mistakes": self.mistakes,
            "confidence_level": self.confidence_level,
            "root_cause": self.root_cause,
            "questions_asked": len([m for m in self.conversation_history if m["role"] == "assistant"]),
            "conversation_length": len(self.conversation_history)
        }
