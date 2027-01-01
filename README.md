# LangChain + FastAPI Learning Project

A starter project demonstrating **LangChain with Google Gemini (`gemini-3.5-flash-lite`)** exposed through a layered **FastAPI** backend — with a detailed walkthrough of **tool calling** below.

---

## Project Structure

This project follows the standard layered FastAPI pattern (similar to Controller → Service → Repository in Java/Spring):

```text
project3/
├── main.py                              # FastAPI entry point (registers routers)
├── requirements.txt                     # Python dependencies
├── routers/                             # HTTP routes (equivalent to Controllers)
│   ├── recommendation_router.py         # /api/v1/recommendations/*
│   └── test_router.py                   # Sandbox routes for learning LangChain
├── schemas/                             # Pydantic request/response models (DTOs)
│   └── recommendation.py
├── services/                            # Business logic & LangChain workflows
│   ├── recommendation_service.py
│   ├── gemini_llm.py
│   ├── prompt_generator.py
│   ├── chain.py
│   └── langchainv1/
│       └── tool.py                      # Manual tool-calling loop example
└── repositories/                        # External integrations (LLM / DB clients)
    └── llm_repository.py
```

---

## Setup & Running Locally

### 1. Create / activate virtual environment & install dependencies
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure your Gemini API key
Get a free key from [Google AI Studio](https://aistudio.google.com/apikey) and set `GOOGLE_API_KEY`:

- **PyCharm Run/Debug Configuration:** add `GOOGLE_API_KEY=your_key_here` under **Environment variables**.
- **Terminal:**
  ```bash
  export GOOGLE_API_KEY="your_key_here"
  ```
- **Jupyter Notebooks (`.ipynb`):** notebooks run in a separate process from PyCharm's FastAPI run config, so set `os.environ["GOOGLE_API_KEY"] = "your_key_here"` in Cell 1, or load it from a `.env` file using `python-dotenv` (never commit your API key to Git).

### 3. Run the FastAPI server
```bash
uvicorn main:app --reload
```
Open `http://127.0.0.1:8000/docs` for interactive Swagger UI testing.

---

## Deep Dive: How LangChain Tool Calling Works

This section walks through [`services/langchainv1/tool.py`](services/langchainv1/tool.py) line by line.

### The Core Rule: LLM APIs Are Stateless
Just like a REST API, **Gemini does not remember anything between requests**.
- Every `.invoke(...)` call is a **brand-new HTTP request**.
- If you want Gemini to remember what happened earlier in a conversation, your Python code must send the **entire `messages` list (context)** back on the next call.

---

### What `bind_tools()` Actually Does (No API Call Yet)

```python
model = init_chat_model("google_genai:gemini-3.5-flash-lite")
model_with_tools = model.bind_tools([getWeather])
```

- Neither line sends a network request.
- `model_with_tools` is a local LangChain wrapper (`RunnableBinding`) containing:
  1. Your Gemini chat model (`gemini-3.5-flash-lite`)
  2. The **JSON schema** generated from `@tool def getWeather(place: str) -> str`:

```json
{
  "name": "getWeather",
  "description": "Get the weather at a location and give a two-line answer.",
  "parameters": {
    "type": "object",
    "properties": {
      "place": { "type": "string" }
    },
    "required": ["place"]
  }
}
```

> **Important:** Gemini **never sees your Python code** (`return f"it's sunny in {place}"`). It only sees the tool's name, docstring description, and parameter types.

---

### The 3-Step Tool-Calling Loop

`bind_tools()` **does not automatically execute your Python function**. When Gemini needs a tool, it returns a **request** telling your code which function and arguments to run.

```mermaid
sequenceDiagram
    participant App as Your Python App
    participant Gemini as Gemini API
    participant Tool as getWeather() (Python)

    Note over App: messages = [HumanMessage("weather in Jorhat")]
    App->>Gemini: Call #1: messages + getWeather tool schema
    Gemini-->>App: ai_msg (AIMessage with tool_calls: getWeather(place="Jorhat"))
    Note over App: messages.append(ai_msg)

    App->>Tool: getWeather.invoke(tool_call) (local Python)
    Tool-->>App: tool_result (ToolMessage: "it's sunny in Jorhat")
    Note over App: messages.append(tool_result)

    App->>Gemini: Call #2: [HumanMessage, ai_msg, tool_result]
    Gemini-->>App: final_response (AIMessage with final text answer)
```

---

### Step-by-Step JSON Walkthrough

#### Step 1 — First LLM call (`ai_msg = model_with_tools.invoke(messages)`)

**Input sent to Gemini:**
```json
{
  "messages": [
    { "role": "user", "content": "what the weather like in Jorhat" }
  ],
  "tools": [
    { "name": "getWeather", "parameters": { "place": "string" } }
  ]
}
```

**Output returned (`ai_msg`):**
```json
{
  "type": "ai",
  "content": [],
  "tool_calls": [
    {
      "name": "getWeather",
      "args": { "place": "Jorhat" },
      "id": "call_123",
      "type": "tool_call"
    }
  ]
}
```
- `content` is empty because Gemini hasn't answered the question yet.
- `tool_calls` contains the function name, extracted arguments, and a unique `id`.

#### Step 2 — Local Python execution (`tool_result = getWeather.invoke(item)`)

Your code runs `getWeather(place="Jorhat")` locally (no LLM API call). LangChain wraps the return string into a `ToolMessage` with the matching `tool_call_id`:

```json
{
  "type": "tool",
  "name": "getWeather",
  "tool_call_id": "call_123",
  "content": "it's sunny in Jorhat"
}
```

#### Step 3 — Second LLM call (`final_response = model_with_tools.invoke(messages)`)

**Input sent to Gemini (the full `messages` context):**
```json
{
  "messages": [
    { "role": "user", "content": "what the weather like in Jorhat" },
    {
      "type": "ai",
      "content": [],
      "tool_calls": [
        { "name": "getWeather", "args": { "place": "Jorhat" }, "id": "call_123" }
      ]
    },
    {
      "type": "tool",
      "name": "getWeather",
      "tool_call_id": "call_123",
      "content": "it's sunny in Jorhat"
    }
  ]
}
```

**Output returned (`final_response`):**
```json
{
  "type": "ai",
  "content": [
    {
      "type": "text",
      "text": "It is currently sunny in Jorhat.\nEnjoy the clear and pleasant weather!"
    }
  ],
  "tool_calls": []
}
```

Calling `final_response.text.strip()` extracts just the clean text reply.

---

### Why You Must Append BOTH `ai_msg` and `tool_result`

Every item in `messages` has a specific job on Call #2:

| Item in `messages` | Why Gemini needs it |
|---|---|
| `HumanMessage` | Tells Gemini what the user originally asked. |
| `AIMessage` (`ai_msg`) | Records the exact `tool_call` (`id: "call_123"`) Gemini requested — plus Gemini's internal thought-signature metadata (`__gemini_function_call_thought_signatures__`). |
| `ToolMessage` (`tool_result`) | Links the Python function's output back to `call_123` via `tool_call_id`. |

If you omit `ai_msg`, the `ToolMessage` becomes an orphan with no matching request. If you omit `HumanMessage`, Gemini loses the original question.

---

### Quick Summary Table

| Line | Sends request to Gemini? | What it does |
|---|---|---|
| `init_chat_model("google_genai:gemini-3.5-flash-lite")` | No | Creates the Gemini client object locally. |
| `model.bind_tools([getWeather])` | No | Attaches the tool JSON schema locally. |
| `ai_msg = model_with_tools.invoke(messages)` | **Yes (Call #1)** | Returns a `tool_call` request (`content` is empty). |
| `messages.append(ai_msg)` | No | Saves the AI's request into local conversation history. |
| `tool_result = getWeather.invoke(item)` | No | Runs your Python function and returns a `ToolMessage`. |
| `messages.append(tool_result)` | No | Saves the tool's output into local conversation history. |
| `final_response = model_with_tools.invoke(messages)` | **Yes (Call #2)** | Uses the full context to produce the final answer. |

> **Tip:** In real apps, `create_agent(model="google_genai:gemini-3.5-flash-lite", tools=[getWeather])` runs this entire loop automatically until the model finishes calling tools and returns a final answer.

---

### Debugging Tip (PyCharm)

When paused on a breakpoint in **Threads & Variables** (or the **Console** tab), you can inspect the exact JSON payloads:

```python
# Inspect the attached tool schema
import json; print(json.dumps(model_with_tools.kwargs, indent=2))

# Inspect a single message (ai_msg, tool_result, or final_response)
import json; print(json.dumps(ai_msg.model_dump(), indent=2))

# Inspect the full conversation context sent to Gemini
import json; print(json.dumps([m if isinstance(m, dict) else m.model_dump() for m in messages], indent=2))
```
