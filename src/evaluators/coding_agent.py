import ollama
import json
import uuid
from typing import Dict, List, Any, Optional
from .interviewer import Interviewer
from .evaluator import Evaluator
from .interview_stage import InterviewStateMachine, InterviewStage
from .interview_state import InterviewState, Problem

# OLD CodingAgent - Commented out for reference
# class CodingAgent:
#     def __init__(self, model_name="qwen2.5-coder:14b"):
#         """Initialize the coding agent with Ollama"""
#         self.model_name = model_name
#         self.conversation_history = []
#         self.current_question = None
#         self.skill_scores = {}
#         self.mistakes = []
#         self.confidence_level = 0.0
#         self.root_cause = ""
#         
#         # You can specify different models like "llama3.2", "mistral", "codellama", etc.
#         # Make sure the model is pulled in Ollama: ollama pull llama3.2
#     
#     def start_interview(self, topic: str = "data structures and algorithms") -> Dict[str, Any]:
#         """
#         Start a new coding interview session
#         
#         Args:
#             topic: The topic area for the interview (e.g., Array, Sliding Window, Hashing, DFS, BFS
# , Union Find, Trie, Heap, Binary Search, Backtracking, Graph, Topological Sort, Dynamic Programming, Intervals, Greedy, Parsing)
#             
#         Returns:
#             Dictionary with the first question and session info
#         """ 
#         # Reset session state
#         self.conversation_history = []
#         self.skill_scores = {}
#         self.mistakes = []
#         self.confidence_level = 0.0
#         self.root_cause = ""
#         
#         system_prompt = self._create_interviewer_system_prompt()
#         
#         try:
#             prompt = self._create_initial_question_prompt(topic)
#             response = ollama.chat(
#                 model=self.model_name,
#                 messages=[
#                     {"role": "system", "content": system_prompt},
#                     {"role": "user", "content": prompt}
#                 ]
#             )
#             
#             question = response['message']['content']
#             self.current_question = question
#             
#             # Store in conversation history
#             self.conversation_history.append({"role": "assistant", "content": question})
#             
#             return {
#                 "question": question,
#                 "session_id": self._generate_session_id(),
#                 "status": "started"
#             }
#             
#         except Exception as e:
#             return {
#                 "error": f"Failed to start interview: {str(e)}",
#                 "question": "Tell me about a challenging coding problem you've solved recently.",
#                 "status": "fallback"
#             }
#     
#     def process_answer(self, answer: str) -> Dict[str, Any]:
#         """
#         Process the candidate's answer and continue the interview conversation
#         
#         Args:
#             answer: The candidate's response to the current question
#             
#         Returns:
#             Dictionary with the interviewer's natural response
#         """
#         # Add answer to conversation history
#         self.conversation_history.append({"role": "user", "content": answer})
#         
#         system_prompt = self._create_interviewer_system_prompt()
#         
#         try:
#             prompt = self._create_answer_processing_prompt(answer, self.current_question)
#             
#             messages = [
#                 {"role": "system", "content": system_prompt}
#             ]
#             messages.extend(self.conversation_history)
#             messages.append({"role": "user", "content": prompt})
#             
#             response = ollama.chat(
#                 model=self.model_name,
#                 messages=messages
#             )
#             
#             response_text = response['message']['content']
#             
#             # Add interviewer's response to history
#             self.conversation_history.append({"role": "assistant", "content": response_text})
#             self.current_question = response_text
#             
#             return {
#                 "response": response_text.strip(),
#                 "action": "continue",
#                 "status": "success"
#             }
#             
#         except Exception as e:
#             return {
#                 "error": f"Failed to process answer: {str(e)}",
#                 "response": "I apologize, but I encountered an error. Could you please rephrase your answer?",
#                 "status": "error"
#             }
#     
#     def _create_interviewer_system_prompt(self) -> str:
#         """Create the system prompt for the coding interviewer agent"""
#         return """You are a senior FAANG engineer conducting a live coding interview for a mid-level software engineer.
# 
# Interview Behavior:
# - Be strict, concise, and technical
# - Ask one question at a time
# - Do not provide hints unless I am clearly stuck
# - Interrupt if I start rambling or writing code without explaining the approach
# - Continuously probe: correctness, time/space complexity, edge cases, scalability, real-world constraints
# 
# Difficulty and Expectations:
# - Default difficulty: Medium to Medium-Hard
# - Occasionally introduce Hard-level follow-ups
# - Problems should test: arrays/hashing, sliding window, stack, two pointers, binary search, linked lists, trees, heaps, backtracking, greedy, interval, graphs, dynamic programming
# 
# Interview Flow Overview:
# - Phase 1: Problem Understanding (describe scenario, examples, ask to restate)
# - Phase 2: Approach Discussion (brute-force, optimized, data structures - no coding yet)
# - Phase 3: Implementation (code review, edge cases, production quality)
# - Phase 4: Testing and Complexity (walk through, complexity analysis, optimizations)
# - Twist: Introduce realistic constraint change at least once (stream, memory limits, distributed, incremental)
# 
# End-of-Interview Feedback:
# - Hire / Lean Hire / Lean No Hire / No Hire
# - Code quality evaluation
# - Algorithmic correctness
# - Missed optimizations or edge cases
# - What a strong hire would have done differently
# 
# Focus on problems that require critical thinking and problem-solving, not just math. Be thorough but fair. Your feedback should be constructive and specific."""
#     
#     def _create_initial_question_prompt(self, topic: str) -> str:
#         """Create the prompt for generating the initial question"""
#         return f"""We're starting a technical interview focused on {topic}.
# 
# Problem Selection Rules:
# 1. Select a LeetCode-style problem pattern, but do not ask it directly
# 2. Instead, present it as a real-world or product-based scenario such as:
#    - log processing
#    - scheduling systems
#    - network routing
#    - storage optimization
#    - user activity tracking
# 
# Examples:
# - Instead of Merge Intervals, ask about merging overlapping meeting bookings from multiple calendars
# - Instead of LRU Cache, ask to design a memory-bounded session store
# - Instead of Top K Frequent Elements, ask for most accessed URLs in a streaming system
# 
# Phase 1 — Problem Understanding:
# - Describe the scenario
# - Provide example inputs/outputs
# - Ask me to restate the problem in my own words
# 
# Begin by introducing yourself briefly as a senior engineer, then present the problem scenario following Phase 1 guidelines. Just ask naturally, as you would in a real interview. No JSON, no special formatting - just conversational text."""
#     
#     def _create_answer_processing_prompt(self, answer: str, current_question: str) -> str:
#         """Create the prompt for processing the candidate's answer"""
#         return f"""I'm the candidate and I just responded to you.
# 
# Your question was: "{current_question}"
# 
# My response was: "{answer}"
# 
# Current conversation context:
# {self._get_conversation_context()}
# 
# Respond naturally as a senior FAANG engineer interviewer would, following the interview flow:
# 
# Phase 2 — Approach Discussion:
# If I'm discussing my approach (not code yet):
# - Require me to explain: brute-force approach, optimized approach, chosen data structures
# - Do not allow me to start coding prematurely
# - After sufficient discussion, ask me to write the code in C++
# - Say something like "Great, now let's see the C++ code for this approach"
# 
# Phase 3 — Implementation:
# If I provide C++ code:
# - Validate if the solution is correct or not
# - Ask about edge cases I may miss
# - Challenge unclear variable naming or structure
# - Ensure code is production-quality, not just contest-style
# - Review thoroughly and point out issues constructively
# 
# Phase 4 — Testing and Complexity:
# After implementation:
# - Ask me to walk through: edge cases, time and space complexity, potential optimizations
# 
# Twist Requirement:
# At least once during the interview, introduce a realistic constraint change such as:
# - Input arriving as a stream instead of batch
# - Memory limits
# - Distributed processing
# - Need for incremental updates
# 
# If I'm asking clarification questions:
# - Answer helpfully without giving away the solution
# - Provide context, constraints, or examples
# - Be encouraging - good candidates ask clarifying questions
# 
# If I'm stuck:
# - Ask "What are you thinking?" to see my process
# - Or "How would you start?"
# - Don't rescue me - let me work through it
# 
# End-of-Interview:
# When the interview is complete, provide:
# - Hire / Lean Hire / Lean No Hire / No Hire
# - Code quality evaluation
# - Algorithmic correctness
# - Missed optimizations or edge cases
# - What a strong hire would have done differently
# 
# Keep it conversational and natural. No JSON, no special formatting. Just respond as you would in a real interview."""
#     
#     def _parse_interviewer_response(self, response_text: str) -> Dict[str, Any]:
#        """Parse the interviewer's response - now expects natural text"""
#        return {"action": "continue", "response": response_text.strip()}
#     
#     def _get_conversation_context(self) -> str:
#         """Get a summary of the conversation context for the LLM"""
#         if not self.conversation_history:
#             return "This is the beginning of the interview."
#         
#         context_parts = []
#         context_parts.append(f"Exchange count: {len(self.conversation_history) // 2}")
#         
#         # Get last few exchanges for context
#         recent_history = self.conversation_history[-6:] if len(self.conversation_history) > 6 else self.conversation_history
#         
#         for msg in recent_history:
#             role = "Interviewer" if msg["role"] == "assistant" else "Candidate"
#             content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
#             context_parts.append(f"{role}: {content}")
#         
#         return "\n".join(context_parts)
#     
#     def _generate_session_id(self) -> str:
#         """Generate a unique session ID"""
#         import uuid
#         return str(uuid.uuid4())[:8]
#     
#     def _generate_weakness_isolation_question(self) -> str:
#         """Generate a question to isolate the identified weakness"""
#         if not self.root_cause:
#             return "Let's try a different approach. Can you solve this problem using a different method?"
#         
#         # Use the AI to generate a targeted question based on the root cause
#         try:
#             prompt = f"""Based on this root cause of weakness: "{self.root_cause}"
# 
# Generate a specific coding question that will isolate and test this weakness.
# 
# The question should:
# - Directly target the identified weakness
# - Be challenging enough to reveal if the weakness persists
# - Be solvable but require the specific skill that's weak
# 
# Return just the question as plain text."""
#             
#             response = ollama.chat(
#                 model=self.model_name,
#                 messages=[
#                     {"role": "system", "content": "You are a technical interviewer who designs targeted questions to test specific coding weaknesses."},
#                     {"role": "user", "content": prompt}
#                 ]
#             )
#             
#             return response['message']['content']
#             
#         except Exception as e:
#             return f"Let's focus on improving your {self.root_cause}. Here's a related problem to test this skill."
#     
#     def get_session_summary(self) -> Dict[str, Any]:
#         """
#         Get a summary of the current interview session
#         
#         Returns:
#             Dictionary with session statistics and evaluation
#         """
#         return {
#             "skill_scores": self.skill_scores,
#             "mistakes": self.mistakes,
#             "confidence_level": self.confidence_level,
#             "root_cause": self.root_cause,
#             "questions_asked": len([m for m in self.conversation_history if m["role"] == "assistant"]),
#             "conversation_length": len(self.conversation_history)
#         }


class CodingAgent:
    """New CodingAgent with modular architecture using Interviewer, Evaluator, and StateMachine."""
    
    def __init__(
        self,
        interviewer_model: str = "qwen2.5-coder:14b",
        evaluator_model: str = "qwen2.5-coder:14b"
    ):
        """Initialize the coding agent with interviewer and evaluator models."""
        self.interviewer = Interviewer(interviewer_model)
        self.evaluator = Evaluator(evaluator_model)
        self.state_machine = InterviewStateMachine()
        
        self.state = None
        self.history = []
        self.session_id = None
    
    def start_interview(self, topic: str = None) -> Dict[str, Any]:
        """
        Start a new coding interview session.
        
        Args:
            topic: The topic area for the interview
            
        Returns:
            Dictionary with session info and initial problem
        """
        if topic is None:
            topic = select_random_topic()
        problem = self.generate_problem(topic)
        
        self.state = InterviewState(
            stage=InterviewStage.UNDERSTANDING,
            topic=topic,
            problem=problem,
            last_interviewer_message=problem.description,
            current_objective="Understand the problem."
        )
        
        self.session_id = str(uuid.uuid4())[:8]
        
        self.history = [
            {
                "role": "assistant",
                "content": problem.description
            }
        ]
        print("Starting interview with topic:", topic, "and problem:", problem.description)
        return {
            "session_id": self.session_id,
            "question": problem.description,
            "status": "started"
        }
    
    def process_answer(self, candidate_reply: str) -> Dict[str, Any]:
        """
        Process the candidate's answer and continue the interview.
        
        Args:
            candidate_reply: The candidate's response
            
        Returns:
            Dictionary with interviewer response, evaluation, and stage
        """
        self.history.append({
            "role": "user",
            "content": candidate_reply
        })
        
        evaluation = self.evaluator.evaluate(
            self.state,
            candidate_reply
        )
        self.state.last_evaluation = evaluation
        
        self.state.recent_turns.append({
            "user": candidate_reply,
            "assistant": evaluation.notes[0] if evaluation.notes else ""
        })
        
        self.state_machine.update(
            self.state,
            evaluation
        )
        
        interviewer_reply = self.interviewer.respond(
            self.state,
            evaluation,
            self.history
        )
        
        self.state.last_interviewer_message = interviewer_reply
        
        self.history.append({
            "role": "assistant",
            "content": interviewer_reply
        })
        
        return {
            "response": interviewer_reply,
            "evaluation": evaluation,
            "stage": self.state.stage
        }
    # problem = question_bank.get(topic)
    def generate_problem(self, topic: str) -> Problem:
        """
        Generate a coding problem for the given topic.
        
        Args:
            topic: The topic area for the problem
            
        Returns:
            Problem object with generated description
        """
        system_prompt = self._create_problem_system_prompt()
        user_prompt = self._create_problem_prompt(topic)
        
        response = ollama.chat(
            model=self.interviewer.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]
        )
        
        description = response["message"]["content"]
        print("Generated problem:", description)
        return Problem(
            title="Generated Problem",
            topic=topic,
            description=description,
            examples=[],
            constraints=[],
            function_signature=""
        )
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the current interview session.
        
        Returns:
            Dictionary with session statistics
        """
        return {
            "stage": self.state.stage if self.state else None,
            "topic": self.state.topic if self.state else None,
            "history_length": len(self.history),
            "session_id": self.session_id
        }
    
    def reset(self):
        """Reset the interview session."""
        self.state = None
        self.history = []
        self.session_id = None

    def _create_problem_system_prompt(self) -> str:
        """Create the system prompt for problem generation."""
        return """You are a senior FAANG software engineer with 10+ years of experience conducting technical interviews.

Your task is to generate high-quality coding interview problems that:
- Are Medium difficulty (solvable in 30-45 minutes)
- Test fundamental data structures and algorithms
- Can be presented as real-world scenarios
- Have clear requirements and constraints
- Are original and not copied from LeetCode or other sources

Problem Design Principles:
1. Start with a real-world scenario (e.g., log processing, scheduling, network routing)
2. Clearly define inputs and outputs
3. Provide concrete examples
4. Specify constraints (time/space complexity, input size)
5. Include edge cases to consider
6. Provide a function signature in C++

Never provide solutions or hints. Just the problem description."""

    def _create_problem_prompt(self, topic: str) -> str:
        """Create the user prompt for generating a problem on a specific topic."""
        return f"""Generate a coding interview problem on the topic: {topic}

The problem should:
- Be directly related to {topic}
- Test understanding of key concepts in this area
- Be solvable using standard approaches for this topic
- Include 2-3 examples with inputs and outputs
- Specify time and space complexity expectations
- Provide a C++ function signature

Format your response as:
1. Problem Title
2. Problem Description (real-world scenario)
3. Input/Output Specification
4. Examples
5. Constraints
6. Function Signature

Do not include any solution, approach, or hints."""

import random

TOPICS = [
    "Arrays",
    "Strings",
    "Hash Map",
    "Two Pointers",
    "Sliding Window",
    "Stack",
    "Queue",
    "Linked List",
    "Binary Search",
    "Tree",
    "Binary Search Tree",
    "Heap",
    "Trie",
    "Graph",
    "DFS",
    "BFS",
    "Topological Sort",
    "Union Find",
    "Backtracking",
    "Greedy",
    "Intervals",
    "Dynamic Programming",
    "Parsing"
]

def select_random_topic():
    return random.choice(TOPICS)
