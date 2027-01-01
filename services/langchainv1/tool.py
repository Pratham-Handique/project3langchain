from langchain.chat_models import init_chat_model
from langchain.tools import tool


@tool
def getWeather(place: str) -> str:
    """Get the weather at a location and give a two-line answer."""
    return f"it's sunny in {place}"


def response():
    model = init_chat_model("google_genai:gemini-3.5-flash-lite")
    model_with_tools = model.bind_tools([getWeather])
    return toolExecution(model_with_tools)


def toolExecution(model_with_tools):
    # Conversation history (context) sent to the AI
    messages = [{"role": "user", "content": "what the weather like in Jorhat"}]

    # --- STEP 1: AI CONTEXT / TOOL CALL REQUEST ---
    # Gemini doesn't know the weather yet and doesn't execute tools itself.
    # Instead, it returns an AIMessage containing tool_calls:
    #   [{"name": "getWeather", "args": {"place": "Jorhat"}, "id": "...", "type": "tool_call"}]
    ai_msg = model_with_tools.invoke(messages)
    messages.append(ai_msg)  # Keep the AI's tool request in context for Step 3

    # --- STEP 2: LOCAL TOOL EXECUTION (Python) ---
    # Your code actually runs getWeather(place="Jorhat").
    # tool_result is a ToolMessage: "it's sunny in Jorhat"
    for item in ai_msg.tool_calls:
        tool_result = getWeather.invoke(item)
        messages.append(tool_result)  # Add tool output to context for Step 3

    # --- STEP 3: FINAL AI RESPONSE ---
    # Gemini now receives: [user question, ai_msg (tool request), tool_result]
    # Using that full context, it writes the actual human-readable answer.
    final_response = model_with_tools.invoke(messages)
    return final_response.text.strip()
