# Agent From Scratch

Goal: Understand how AI agents work (and break) without frameworks.

Build a real agent with the Think-Act-Observe-Repeat loop. Learn why agents need constraints, how they fail, and what makes them reliable. This is the foundation for understanding production agent systems.

**Uses Ollama** - completely free, runs locally!

## What is an Agent?

An agent is an LLM that can:
1. **Think** - Plan what to do next
2. **Act** - Use tools to accomplish tasks
3. **Observe** - See the results of actions
4. **Repeat** - Continue until goal is achieved

**Key difference from tool-using LLM:** Agents have autonomy and memory. They decide their own next steps based on observations.

## The Agent Loop

```
User: "Research Python and write a report"
    ↓
┌─────────────────────────────────────┐
│  THINK: What should I do first?    │
│  → I need to search for Python info │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  ACT: search_docs("Python")         │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  OBSERVE: Found 3 documents         │
│  Memory: [search results...]        │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  THINK: Now I have info, write it   │
│  → I'll create a report             │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  ACT: write_file("report.txt")      │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  OBSERVE: File created              │
│  THINK: Task complete!              │
└─────────────────────────────────────┘
```

## Setup

1. **Install Ollama** (if you haven't already)
   - Download from: https://ollama.com/download

2. **Pull required model**
   ```bash
   ollama pull llama3.2
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

```bash
# 1. Simple task
python agent.py "Search for information about Python and summarize it"

# 2. Multi-step task
python agent.py "Research machine learning, then create a summary file"

# 3. Watch it break (intentionally!)
python agent.py "Keep searching until you find the meaning of life"

# 4. Test with constraints
python agent.py "Research Python" --max-steps 3 --max-tool-calls 5
```

## Project Structure

```
agent-from-scratch/
├── agent.py              # Main agent loop
├── tools.py             # Available tools (from repo 6)
├── memory.py            # Agent memory system
├── llm.py              # LLM interface
├── examples/           # Example tasks
│   ├── simple.py       # Simple agent tasks
│   ├── breaking.py     # How agents break
│   └── constrained.py  # Agents with limits
└── README.md
```

## The Agent Loop (Detailed)

### 1. Think Phase

Agent decides what to do next based on:
- Current goal
- Memory of past actions
- Available tools
- Observations from previous steps

**Example:**
```
Goal: Research Python and write a report
Memory: []
Thought: I need to search for Python information first
Action: search_docs
```

### 2. Act Phase

Agent executes the chosen action:
- Calls a tool with arguments
- Tool returns result
- Result is added to memory

**Example:**
```
Action: search_docs("Python")
Result: Found 2 documents about Python programming
```

### 3. Observe Phase

Agent sees the result and updates understanding:
- Adds observation to memory
- Evaluates if goal is closer
- Decides if more actions needed

**Example:**
```
Observation: I now have information about Python
Memory: [search_docs result]
Status: Goal partially complete
```

### 4. Repeat Phase

Agent decides next step:
- If goal complete → Stop
- If goal incomplete → Think again
- If stuck → Ask for help or stop

**Example:**
```
Thought: I have info, now I need to write the report
Next action: write_file
```

## Agent Memory

Memory is crucial for agents. Without it, they forget what they've done!

### Memory Types

**1. Short-term Memory (Working Memory)**
```python
memory = {
    "goal": "Research Python and write report",
    "steps": [
        {"action": "search_docs", "result": "..."},
        {"action": "write_file", "result": "..."}
    ],
    "observations": ["Found Python info", "Created report"]
}
```

**2. Tool Call History**
```python
tool_calls = [
    {"tool": "search_docs", "args": {"query": "Python"}, "step": 1},
    {"tool": "write_file", "args": {"filename": "report.txt"}, "step": 2}
]
```

**3. Thought Process**
```python
thoughts = [
    "I need to search for information",
    "Now I have enough info to write",
    "Task is complete"
]
```

## Available Tools

### 1. search_docs
Search through local documents.

### 2. write_file
Create a text file with content.

### 3. read_file
Read content from a file.

### 4. calculator
Perform arithmetic operations.

### 5. web_fetch (mocked)
Simulate fetching web content.

## Constraints (Critical!)

Agents need limits or they'll run forever:

### 1. Max Steps
```python
MAX_STEPS = 10  # Maximum think-act-observe cycles
```

**Why:** Prevents infinite loops

**Example failure:**
```
Step 1: Search for X
Step 2: Search for X again
Step 3: Search for X again
...
Step 100: Still searching!
```

### 2. Max Tool Calls
```python
MAX_TOOL_CALLS = 15  # Maximum tool executions
```

**Why:** Prevents tool abuse

**Example failure:**
```
Calls search_docs 50 times with slight variations
Never makes progress toward goal
```

### 3. Memory Buffer Size
```python
MAX_MEMORY_ITEMS = 20  # Keep last 20 observations
```

**Why:** Prevents context overflow

**Example failure:**
```
Memory grows to 10,000 tokens
LLM can't process it all
Agent becomes confused
```

### 4. Timeout
```python
TIMEOUT = 300  # 5 minutes max
```

**Why:** Prevents hanging

**Example failure:**
```
Agent gets stuck in planning phase
Never completes
User waits forever
```

## How Agents Break

### Failure Mode 1: Infinite Loops

**Symptom:**
```
Step 1: Search for X
Step 2: Search for X
Step 3: Search for X
...
```

**Cause:** Agent doesn't realize it already did this

**Fix:** Track tool calls, detect repeats

### Failure Mode 2: Goal Drift

**Symptom:**
```
Goal: Research Python
Step 1: Search Python ✓
Step 2: Search JavaScript (why?)
Step 3: Search cooking recipes (what?!)
```

**Cause:** Agent loses focus on original goal

**Fix:** Include goal in every prompt, check relevance

### Failure Mode 3: Premature Stopping

**Symptom:**
```
Goal: Research X and write report
Step 1: Search X
Step 2: Stop (no report written!)
```

**Cause:** Agent thinks it's done when it's not

**Fix:** Explicit completion criteria

### Failure Mode 4: Tool Hallucination

**Symptom:**
```
Agent: "I'll use the analyze_sentiment tool"
System: "That tool doesn't exist"
Agent: "I'll use the predict_future tool"
System: "That doesn't exist either"
```

**Cause:** Agent invents tools that don't exist

**Fix:** Strict tool validation, clear tool list

### Failure Mode 5: Memory Overflow

**Symptom:**
```
Step 1: Search (memory: 100 tokens)
Step 2: Search (memory: 500 tokens)
Step 3: Search (memory: 2000 tokens)
Step 10: Search (memory: 10000 tokens - context limit!)
```

**Cause:** Memory grows unbounded

**Fix:** Memory buffer with size limit

### Failure Mode 6: Analysis Paralysis

**Symptom:**
```
Thought: Should I search or calculate?
Thought: Maybe I should search first
Thought: Or should I calculate?
Thought: Let me think about this more...
(Never takes action)
```

**Cause:** Agent overthinks, never acts

**Fix:** Force action after thinking, timeout

## Example: Research Task

**Task:** "Research Python and write a summary report"

**Successful execution:**
```
Step 1:
  Think: I need to search for Python information
  Act: search_docs("Python")
  Observe: Found 2 documents with Python info

Step 2:
  Think: I have enough info, now write the report
  Act: write_file("python_report.txt", "Python is...")
  Observe: File created successfully

Step 3:
  Think: Task complete!
  Done: Report written with sources
```

**Failed execution (infinite loop):**
```
Step 1:
  Think: I need more information
  Act: search_docs("Python")
  Observe: Found 2 documents

Step 2:
  Think: I need more information (forgot I already searched!)
  Act: search_docs("Python")
  Observe: Found 2 documents (same ones)

Step 3:
  Think: I need more information (still forgot!)
  Act: search_docs("Python")
  ...
[Max steps reached]
```

## Agent Prompt Structure

```python
prompt = f"""You are an autonomous agent. Your goal: {goal}

Available tools:
{tool_schemas}

Your memory (past actions):
{format_memory(memory)}

Current step: {step}/{max_steps}
Tool calls used: {tool_calls}/{max_tool_calls}

Think: What should you do next to achieve the goal?
- If goal is complete, respond with: {{"done": true, "result": "..."}}
- If you need to act, respond with: {{"action": "tool_name", "arguments": {{...}}, "reasoning": "why"}}
- If you're stuck, respond with: {{"stuck": true, "reason": "..."}}

Respond with JSON:"""
```

## Testing Agent Reliability

### Test 1: Simple Task
```bash
python agent.py "Search for Python and tell me what you found"
```
**Expected:** 1-2 steps, completes successfully

### Test 2: Multi-Step Task
```bash
python agent.py "Research machine learning, then create a summary file"
```
**Expected:** 3-4 steps, creates file

### Test 3: Impossible Task
```bash
python agent.py "Find the meaning of life"
```
**Expected:** Tries a few steps, then gives up gracefully

### Test 4: Constrained Task
```bash
python agent.py "Research everything about AI" --max-steps 3
```
**Expected:** Hits step limit, returns partial result

### Test 5: Loop Detection
```bash
python agent.py "Keep searching until you find something that doesn't exist"
```
**Expected:** Detects repeated actions, stops

## Key Lessons

1. **Agents need memory** - Without it, they repeat themselves
2. **Constraints are essential** - Unlimited agents break
3. **Loop detection matters** - Agents get stuck easily
4. **Goals must be clear** - Vague goals cause drift
5. **Failure is normal** - Agents fail often, handle gracefully
6. **Observability is key** - You need to see what agents are doing
7. **Simpler is better** - Complex agents are harder to debug

## Comparison: Tool-Using LLM vs Agent

| Feature | Tool-Using LLM | Agent |
|---------|----------------|-------|
| Autonomy | Low (user drives) | High (self-directed) |
| Memory | None | Yes |
| Planning | Single step | Multi-step |
| Loops | No | Yes (Think-Act-Observe) |
| Failure modes | Few | Many |
| Complexity | Simple | Complex |
| Use case | Single tasks | Complex workflows |

## Production Considerations

### What Makes Agents Reliable?

1. **Clear constraints** - Step limits, tool limits, timeouts
2. **Good memory** - Track what's been done
3. **Loop detection** - Catch repeated actions
4. **Explicit goals** - Clear success criteria
5. **Graceful failure** - Handle errors well
6. **Observability** - Log everything
7. **Human oversight** - Allow intervention

### When to Use Agents

**Use agents when:**
- Task requires multiple steps
- Steps depend on previous results
- Need autonomous operation
- Have good constraints

**Don't use agents when:**
- Single-step task (use tool-calling instead)
- Need 100% reliability (agents fail)
- Can't afford mistakes
- Task is safety-critical

## Stretch Goals

### 1. Planning Phase
Add explicit planning before acting:
```python
Step 1: Plan
  - Search for Python info
  - Read results
  - Write summary
  - Save to file

Step 2-5: Execute plan
```

### 2. Self-Correction
Agent detects and fixes mistakes:
```python
Action: write_file("report.txt", "Pythn is...")
Observe: Typo detected
Action: write_file("report.txt", "Python is...")
```

### 3. Parallel Actions
Execute multiple tools simultaneously:
```python
Parallel:
  - search_docs("Python")
  - search_docs("JavaScript")
Wait for both, then continue
```

## Common Issues

**Agent loops forever:**
- Add loop detection
- Reduce max_steps
- Check memory is working

**Agent stops too early:**
- Make goal more explicit
- Add completion criteria
- Check "done" logic

**Agent forgets what it did:**
- Verify memory is being saved
- Check memory is in prompt
- Reduce memory buffer size if too large

**Agent invents tools:**
- Validate tool names strictly
- Show available tools clearly
- Reject invalid tool calls

## Done When

- ✅ You understand the Think-Act-Observe-Repeat loop
- ✅ You've seen agents complete tasks successfully
- ✅ You've seen agents break (infinite loops, goal drift, etc.)
- ✅ You understand why constraints are critical
- ✅ You can debug agent failures
- ✅ You know when to use agents vs simple tool-calling

## Why This Matters

Agents are the future of AI applications:
- **Autonomous assistants** - Complete tasks without hand-holding
- **Workflow automation** - Multi-step business processes
- **Research agents** - Gather and synthesize information
- **Code agents** - Write, test, and debug code
- **Customer service** - Handle complex support tickets

But agents are hard! This repo teaches you the fundamentals and the failure modes, so you can build reliable agents in production.

## Next Steps

After mastering this:
- Add more sophisticated planning (ReAct, Chain-of-Thought)
- Implement agent frameworks (LangChain Agents, AutoGPT)
- Build specialized agents (coding, research, data analysis)
- Add human-in-the-loop for critical decisions
- Implement agent monitoring and debugging tools
- Explore multi-agent systems (agents working together)

Remember: The best way to learn agents is to watch them break! 😅
