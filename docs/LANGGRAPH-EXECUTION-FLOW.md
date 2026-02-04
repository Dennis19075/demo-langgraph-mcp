# LangGraph Agent Execution Flow - Complete Example

This document shows a complete example of how messages flow through the WeatherAgent LangGraph.

## Message Types in LangGraph

1. **HumanMessage** - User's input
2. **AIMessage** - LLM's response (can include tool_calls)
3. **ToolMessage** - Result from tool execution

---

## Example: User asks "What's the temperature and wind at -0.23, -78.52?"

### Initial State

```python
state = {
    "messages": [],
    "session_id": "user123"
}
```

---

## 🔄 ROUND 1: User Message → Agent Node

### 1. User sends request via API

```python
POST /api/chat
{
    "message": "What's the temperature and wind at -0.23, -78.52?",
    "session_id": "user123"
}
```

### 2. Initial state created

```python
state = {
    "messages": [
        HumanMessage(content="What's the temperature and wind at -0.23, -78.52?")
    ],
    "session_id": "user123"
}
```

### 3. Graph starts → Entry point: "agent" node

### 4. Agent node executes `_call_model()`

```python
def _call_model(self, state: AgentState) -> AgentState:
    messages = state["messages"]
    # messages = [HumanMessage(...)]

    response = self.llm_with_tools.invoke(messages)
    # LLM sees: User asking for temp and wind at coordinates
    # LLM decides: I need get_satellite_temperature AND get_satellite_wind

    return {"messages": [response]}
```

### 5. LLM returns AIMessage with tool calls

```python
AIMessage(
    content="",  # No text content yet
    tool_calls=[
        {
            "name": "get_satellite_temperature",
            "args": {"lat": -0.23, "lon": -78.52},
            "id": "call_abc123"
        },
        {
            "name": "get_satellite_wind",
            "args": {"lat": -0.23, "lon": -78.52},
            "id": "call_def456"
        }
    ]
)
```

### 6. State updated (messages accumulated)

```python
state["messages"] = [
    HumanMessage(content="What's the temperature and wind at -0.23, -78.52?"),
    AIMessage(content="", tool_calls=[...])  # ← ADDED
]
```

### 7. Conditional edge: `_should_continue()` executes

```python
def _should_continue(self, state: AgentState) -> str:
    messages = state["messages"]
    last_message = messages[-1]  # AIMessage with tool_calls

    if last_message.tool_calls:  # TRUE! Has 2 tool calls
        return "tools"  # ← Route to tools node
    return "end"
```

**Decision: Go to "tools" node** ✅

---

## 🔄 ROUND 2: Tools Node Execution

### 8. Tools node executes (ToolNode)

```python
# ToolNode receives the state
# Extracts tool_calls from last AIMessage
# Executes BOTH tools in parallel/sequence

# Tool 1: get_satellite_temperature(-0.23, -78.52)
result1 = {
    "location": {"lat": -0.23, "lon": -78.52},
    "temperature_celsius": 22,
    "conditions": "Partly cloudy",
    "timestamp": "2026-02-04T10:30:00"
}

# Tool 2: get_satellite_wind(-0.23, -78.52)
result2 = {
    "location": {"lat": -0.23, "lon": -78.52},
    "wind_speed_kmh": 15,
    "wind_direction": "NE",
    "gusts_kmh": 22,
    "timestamp": "2026-02-04T10:30:00"
}
```

### 9. Tools node returns ToolMessages

```python
[
    ToolMessage(
        content='{"temperature_celsius": 22, "conditions": "Partly cloudy", ...}',
        tool_call_id="call_abc123"
    ),
    ToolMessage(
        content='{"wind_speed_kmh": 15, "wind_direction": "NE", ...}',
        tool_call_id="call_def456"
    )
]
```

### 10. State updated (messages accumulated)

```python
state["messages"] = [
    HumanMessage(content="What's the temperature and wind at -0.23, -78.52?"),
    AIMessage(content="", tool_calls=[...]),
    ToolMessage(content='{"temperature_celsius": 22, ...}', tool_call_id="call_abc123"),  # ← ADDED
    ToolMessage(content='{"wind_speed_kmh": 15, ...}', tool_call_id="call_def456")       # ← ADDED
]
```

### 11. Edge: tools → agent (unconditional)

**Back to "agent" node** ✅

---

## 🔄 ROUND 3: Agent Node (Second Call)

### 12. Agent node executes `_call_model()` AGAIN

```python
def _call_model(self, state: AgentState) -> AgentState:
    messages = state["messages"]
    # messages = [HumanMessage, AIMessage, ToolMessage, ToolMessage]

    response = self.llm_with_tools.invoke(messages)
    # LLM sees:
    # 1. User asked for temp and wind
    # 2. I requested 2 tools
    # 3. Temperature result: 22°C, partly cloudy
    # 4. Wind result: 15 km/h, NE direction
    # Decision: I have all the data! Time to answer the user.

    return {"messages": [response]}
```

### 13. LLM returns final AIMessage (no tool calls)

```python
AIMessage(
    content="At coordinates -0.23, -78.52, the current temperature is 22°C with partly cloudy conditions. The wind is blowing from the northeast at 15 km/h with gusts up to 22 km/h.",
    tool_calls=[]  # ← NO TOOL CALLS! Ready to finish
)
```

### 14. State updated (messages accumulated)

```python
state["messages"] = [
    HumanMessage(content="What's the temperature and wind at -0.23, -78.52?"),
    AIMessage(content="", tool_calls=[...]),
    ToolMessage(content='{"temperature_celsius": 22, ...}', tool_call_id="call_abc123"),
    ToolMessage(content='{"wind_speed_kmh": 15, ...}', tool_call_id="call_def456"),
    AIMessage(content="At coordinates -0.23, -78.52...", tool_calls=[])  # ← ADDED
]
```

### 15. Conditional edge: `_should_continue()` executes

```python
def _should_continue(self, state: AgentState) -> str:
    messages = state["messages"]
    last_message = messages[-1]  # AIMessage with content, no tool_calls

    if last_message.tool_calls:  # FALSE! Empty list
        return "tools"
    return "end"  # ← Route to END
```

**Decision: Go to END** ✅

---

## 🎯 Final State

```python
state["messages"] = [
    # [0] User's question
    HumanMessage(content="What's the temperature and wind at -0.23, -78.52?"),

    # [1] LLM decides to call tools
    AIMessage(content="", tool_calls=[
        {"name": "get_satellite_temperature", ...},
        {"name": "get_satellite_wind", ...}
    ]),

    # [2] Temperature tool result
    ToolMessage(content='{"temperature_celsius": 22, "conditions": "Partly cloudy"}', tool_call_id="call_abc123"),

    # [3] Wind tool result
    ToolMessage(content='{"wind_speed_kmh": 15, "wind_direction": "NE"}', tool_call_id="call_def456"),

    # [4] Final answer from LLM
    AIMessage(content="At coordinates -0.23, -78.52, the current temperature is 22°C...", tool_calls=[])
]
```

---

## 📤 Response to User

### 16. Extract final response

```python
def chat(self, message: str, session_id: str = "default") -> str:
    # ... graph execution ...
    result = self.app.invoke(initial_state, config)

    # Extract the last message
    final_message = result["messages"][-1]
    return final_message.content
```

### 17. API returns ChatResponse

```python
{
    "response": "At coordinates -0.23, -78.52, the current temperature is 22°C with partly cloudy conditions. The wind is blowing from the northeast at 15 km/h with gusts up to 22 km/h.",
    "session_id": "user123"
}
```

---

## 📊 Graph Flow Visualization

```
START
  ↓
[HumanMessage] → agent node → [AIMessage with tool_calls]
                      ↓
            _should_continue() → "tools"
                      ↓
                 tools node
                      ↓
    [ToolMessage, ToolMessage] → agent node → [AIMessage no tool_calls]
                                      ↓
                            _should_continue() → "end"
                                      ↓
                                    END
```

---

## 🔑 Key Takeaways

1. **Messages accumulate** - Each node adds to `state["messages"]`, never replaces
2. **LangGraph uses 3 message types**:
   - `HumanMessage` - User input
   - `AIMessage` - LLM output (may have `tool_calls`)
   - `ToolMessage` - Tool execution results
3. **ToolNode executes ALL tool calls** from one AIMessage in a single pass
4. **Routing is automatic** - Based on presence of `tool_calls` in last message
5. **Tools always available** - LLM decides when to use them
6. **Memory persists** - All messages stored per session_id in MemorySaver

---

## 🔄 Multi-Turn Conversation Example

If the user continues in the same session:

```python
# Second user message in same session
state["messages"].append(HumanMessage("What about the fire risk there?"))

# LLM sees ENTIRE history:
# - Previous question about temp/wind
# - Tool results
# - Previous answer
# - New question
# Can reference "there" because it remembers the coordinates!
```

This is why `MemorySaver` and `session_id` are important! 🎯
