"""
Agent memory system for tracking observations and maintaining context.
"""

from typing import List, Dict, Any
from collections import deque


class AgentMemory:
    """
    Memory system for autonomous agents.
    
    Tracks:
    - Goal
    - Observations (actions and results)
    - Thoughts
    """
    
    def __init__(self, max_items: int = 20):
        """
        Initialize memory.
        
        Args:
            max_items: Maximum number of observations to keep
        """
        self.max_items = max_items
        self.goal = ""
        self.observations = deque(maxlen=max_items)
        self.thoughts = []
    
    def set_goal(self, goal: str):
        """Set the agent's goal."""
        self.goal = goal
    
    def add_observation(self, observation: Dict[str, Any]):
        """
        Add an observation to memory.
        
        Args:
            observation: Dict with step, action, arguments, result, reasoning
        """
        self.observations.append(observation)
    
    def add_thought(self, thought: str):
        """Add a thought to memory."""
        self.thoughts.append(thought)
    
    def get_recent_observations(self, n: int = 5) -> List[Dict[str, Any]]:
        """
        Get the n most recent observations.
        
        Args:
            n: Number of observations to return
        
        Returns:
            List of recent observations
        """
        return list(self.observations)[-n:]
    
    def get_all_observations(self) -> List[Dict[str, Any]]:
        """Get all observations."""
        return list(self.observations)
    
    def format_for_prompt(self) -> str:
        """
        Format memory for inclusion in LLM prompt.
        
        Returns:
            Formatted string of observations
        """
        if not self.observations:
            return "No actions taken yet."
        
        formatted = []
        for obs in self.observations:
            step = obs.get("step", "?")
            action = obs.get("action", "unknown")
            args = obs.get("arguments", {})
            result = obs.get("result", {})
            reasoning = obs.get("reasoning", "")
            
            # Format result summary
            if isinstance(result, dict):
                if result.get("success"):
                    result_summary = "Success"
                    if "result" in result:
                        result_summary += f": {str(result['result'])[:50]}"
                else:
                    result_summary = f"Error: {result.get('error', 'Unknown')}"
            else:
                result_summary = str(result)[:50]
            
            entry = f"Step {step}: {action}({args}) → {result_summary}"
            if reasoning:
                entry += f"\n  Reasoning: {reasoning}"
            
            formatted.append(entry)
        
        return "\n".join(formatted)
    
    def clear(self):
        """Clear all memory."""
        self.observations.clear()
        self.thoughts.clear()
    
    def __len__(self):
        """Return number of observations."""
        return len(self.observations)


if __name__ == "__main__":
    # Test memory
    memory = AgentMemory(max_items=5)
    
    memory.set_goal("Test goal")
    
    # Add observations
    for i in range(7):
        memory.add_observation({
            "step": i + 1,
            "action": "test_action",
            "arguments": {"arg": i},
            "result": {"success": True, "result": f"Result {i}"},
            "reasoning": f"Testing step {i}"
        })
    
    print("Memory (should only keep last 5):")
    print(memory.format_for_prompt())
    print(f"\nTotal observations: {len(memory)}")
