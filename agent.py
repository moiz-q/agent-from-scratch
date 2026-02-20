"""
Autonomous agent with Think-Act-Observe-Repeat loop.
"""

import json
import argparse
import time
from typing import Dict, Any, List, Optional
from llm import call_llm
from tools import get_tool_schemas, execute_tool
from memory import AgentMemory


class Agent:
    """
    Autonomous agent that can plan and execute multi-step tasks.
    """
    
    def __init__(
        self,
        max_steps: int = 10,
        max_tool_calls: int = 15,
        max_memory_items: int = 20,
        timeout: int = 300,
        verbose: bool = True
    ):
        """
        Initialize agent.
        
        Args:
            max_steps: Maximum think-act-observe cycles
            max_tool_calls: Maximum tool executions
            max_memory_items: Maximum items in memory buffer
            timeout: Maximum execution time in seconds
            verbose: Print detailed trace
        """
        self.max_steps = max_steps
        self.max_tool_calls = max_tool_calls
        self.max_memory_items = max_memory_items
        self.timeout = timeout
        self.verbose = verbose
        
        self.memory = AgentMemory(max_items=max_memory_items)
        self.tool_schemas = get_tool_schemas()
        self.start_time = None
    
    def run(self, goal: str) -> Dict[str, Any]:
        """
        Run agent to achieve goal.
        
        Args:
            goal: The goal to achieve
        
        Returns:
            Dict with result, steps taken, and status
        """
        if self.verbose:
            print("="*80)
            print("AUTONOMOUS AGENT")
            print("="*80)
            print(f"\nGoal: {goal}\n")
            print(f"Constraints:")
            print(f"  Max steps: {self.max_steps}")
            print(f"  Max tool calls: {self.max_tool_calls}")
            print(f"  Timeout: {self.timeout}s\n")
        
        self.start_time = time.time()
        self.memory.set_goal(goal)
        
        step = 0
        tool_calls = 0
        
        while step < self.max_steps:
            step += 1
            
            # Check timeout
            if time.time() - self.start_time > self.timeout:
                return self._timeout_result(step, tool_calls)
            
            if self.verbose:
                print(f"\n{'='*80}")
                print(f"STEP {step}/{self.max_steps}")
                print(f"{'='*80}")
            
            # THINK: Decide what to do next
            thought = self._think(step, tool_calls)
            
            if thought is None:
                return self._error_result("Failed to generate valid thought", step, tool_calls)
            
            # Check if done
            if thought.get("done"):
                result = thought.get("result", "Task completed")
                if self.verbose:
                    print(f"\n✓ DONE: {result}")
                return self._success_result(result, step, tool_calls)
            
            # Check if stuck
            if thought.get("stuck"):
                reason = thought.get("reason", "Agent is stuck")
                if self.verbose:
                    print(f"\n✗ STUCK: {reason}")
                return self._stuck_result(reason, step, tool_calls)
            
            # ACT: Execute action
            action = thought.get("action")
            arguments = thought.get("arguments", {})
            reasoning = thought.get("reasoning", "")
            
            if not action:
                if self.verbose:
                    print("\n✗ ERROR: No action specified")
                continue
            
            if self.verbose:
                print(f"\nACT: {action}({json.dumps(arguments)})")
                if reasoning:
                    print(f"Reasoning: {reasoning}")
            
            # Check tool call limit
            if tool_calls >= self.max_tool_calls:
                return self._tool_limit_result(step, tool_calls)
            
            # Execute tool
            result = execute_tool(action, arguments)
            tool_calls += 1
            
            if self.verbose:
                print(f"\nRESULT: {json.dumps(result, indent=2)[:200]}...")
            
            # OBSERVE: Add to memory
            observation = {
                "step": step,
                "action": action,
                "arguments": arguments,
                "result": result,
                "reasoning": reasoning
            }
            self.memory.add_observation(observation)
            
            # Check for loops (repeated actions)
            if self._detect_loop():
                if self.verbose:
                    print("\n⚠ WARNING: Loop detected (repeated actions)")
                return self._loop_result(step, tool_calls)
        
        # Max steps reached
        return self._max_steps_result(step, tool_calls)
    
    def _think(self, step: int, tool_calls: int) -> Optional[Dict[str, Any]]:
        """
        Think phase: Decide what to do next.
        
        Args:
            step: Current step number
            tool_calls: Number of tool calls so far
        
        Returns:
            Thought dict or None if failed
        """
        if self.verbose:
            print("\nTHINK: Analyzing situation...")
        
        # Build prompt
        prompt = self._build_prompt(step, tool_calls)
        
        # Get LLM response
        try:
            response = call_llm(prompt, temperature=0.3, json_mode=True)
            
            # Parse response
            thought = self._parse_thought(response)
            
            if thought and self.verbose:
                if thought.get("done"):
                    print(f"Decision: Task complete")
                elif thought.get("stuck"):
                    print(f"Decision: Stuck - {thought.get('reason')}")
                elif thought.get("action"):
                    print(f"Decision: Use {thought['action']} tool")
            
            return thought
        
        except Exception as e:
            if self.verbose:
                print(f"Error in think phase: {e}")
            return None
    
    def _build_prompt(self, step: int, tool_calls: int) -> str:
        """Build prompt for thinking phase."""
        tools_json = json.dumps(self.tool_schemas, indent=2)
        memory_str = self.memory.format_for_prompt()
        
        prompt = f"""You are an autonomous agent working toward a goal.

GOAL: {self.memory.goal}

AVAILABLE TOOLS:
{tools_json}

YOUR MEMORY (past actions and observations):
{memory_str}

CURRENT STATUS:
- Step: {step}/{self.max_steps}
- Tool calls used: {tool_calls}/{self.max_tool_calls}
- Time elapsed: {int(time.time() - self.start_time)}s

THINK: What should you do next to achieve the goal?

IMPORTANT RULES:
1. Review your memory - don't repeat actions you've already done
2. If the goal is complete, respond with: {{"done": true, "result": "description of what you accomplished"}}
3. If you need to act, respond with: {{"action": "tool_name", "arguments": {{...}}, "reasoning": "why this action"}}
4. If you're stuck or can't proceed, respond with: {{"stuck": true, "reason": "why you're stuck"}}
5. DO NOT repeat the same action with the same arguments
6. Make progress toward the goal with each step

Respond with JSON only:"""
        
        return prompt
    
    def _parse_thought(self, response: str) -> Optional[Dict[str, Any]]:
        """Parse LLM response as thought."""
        try:
            thought = json.loads(response)
            return thought
        except json.JSONDecodeError:
            # Try to extract JSON
            try:
                start = response.find('{')
                end = response.rfind('}') + 1
                if start != -1 and end > start:
                    json_str = response[start:end]
                    thought = json.loads(json_str)
                    return thought
            except:
                pass
            return None
    
    def _detect_loop(self) -> bool:
        """
        Detect if agent is stuck in a loop (repeating actions).
        
        Returns:
            True if loop detected
        """
        observations = self.memory.get_recent_observations(5)
        
        if len(observations) < 3:
            return False
        
        # Check if last 3 actions are the same
        last_actions = [
            (obs["action"], json.dumps(obs["arguments"], sort_keys=True))
            for obs in observations[-3:]
        ]
        
        if len(set(last_actions)) == 1:
            return True
        
        return False
    
    def _success_result(self, result: str, steps: int, tool_calls: int) -> Dict[str, Any]:
        """Build success result."""
        return {
            "status": "success",
            "result": result,
            "steps": steps,
            "tool_calls": tool_calls,
            "time": time.time() - self.start_time,
            "memory": self.memory.get_all_observations()
        }
    
    def _error_result(self, error: str, steps: int, tool_calls: int) -> Dict[str, Any]:
        """Build error result."""
        return {
            "status": "error",
            "error": error,
            "steps": steps,
            "tool_calls": tool_calls,
            "time": time.time() - self.start_time,
            "memory": self.memory.get_all_observations()
        }
    
    def _stuck_result(self, reason: str, steps: int, tool_calls: int) -> Dict[str, Any]:
        """Build stuck result."""
        return {
            "status": "stuck",
            "reason": reason,
            "steps": steps,
            "tool_calls": tool_calls,
            "time": time.time() - self.start_time,
            "memory": self.memory.get_all_observations()
        }
    
    def _loop_result(self, steps: int, tool_calls: int) -> Dict[str, Any]:
        """Build loop detected result."""
        return {
            "status": "loop_detected",
            "reason": "Agent is repeating the same actions",
            "steps": steps,
            "tool_calls": tool_calls,
            "time": time.time() - self.start_time,
            "memory": self.memory.get_all_observations()
        }
    
    def _max_steps_result(self, steps: int, tool_calls: int) -> Dict[str, Any]:
        """Build max steps reached result."""
        return {
            "status": "max_steps_reached",
            "reason": f"Reached maximum of {self.max_steps} steps",
            "steps": steps,
            "tool_calls": tool_calls,
            "time": time.time() - self.start_time,
            "memory": self.memory.get_all_observations()
        }
    
    def _tool_limit_result(self, steps: int, tool_calls: int) -> Dict[str, Any]:
        """Build tool limit reached result."""
        return {
            "status": "tool_limit_reached",
            "reason": f"Reached maximum of {self.max_tool_calls} tool calls",
            "steps": steps,
            "tool_calls": tool_calls,
            "time": time.time() - self.start_time,
            "memory": self.memory.get_all_observations()
        }
    
    def _timeout_result(self, steps: int, tool_calls: int) -> Dict[str, Any]:
        """Build timeout result."""
        return {
            "status": "timeout",
            "reason": f"Exceeded timeout of {self.timeout}s",
            "steps": steps,
            "tool_calls": tool_calls,
            "time": time.time() - self.start_time,
            "memory": self.memory.get_all_observations()
        }


def main():
    parser = argparse.ArgumentParser(description="Autonomous agent")
    parser.add_argument("goal", help="Goal for the agent to achieve")
    parser.add_argument("--max-steps", type=int, default=10, help="Maximum steps")
    parser.add_argument("--max-tool-calls", type=int, default=15, help="Maximum tool calls")
    parser.add_argument("--timeout", type=int, default=300, help="Timeout in seconds")
    parser.add_argument("--quiet", action="store_true", help="Suppress detailed output")
    
    args = parser.parse_args()
    
    # Create agent
    agent = Agent(
        max_steps=args.max_steps,
        max_tool_calls=args.max_tool_calls,
        timeout=args.timeout,
        verbose=not args.quiet
    )
    
    # Run agent
    result = agent.run(args.goal)
    
    # Print summary
    if not args.quiet:
        print("\n" + "="*80)
        print("AGENT SUMMARY")
        print("="*80)
    
    print(f"\nStatus: {result['status']}")
    print(f"Steps: {result['steps']}")
    print(f"Tool calls: {result['tool_calls']}")
    print(f"Time: {result['time']:.2f}s")
    
    if result['status'] == 'success':
        print(f"\nResult: {result['result']}")
    elif 'reason' in result:
        print(f"\nReason: {result['reason']}")
    elif 'error' in result:
        print(f"\nError: {result['error']}")


if __name__ == "__main__":
    main()
