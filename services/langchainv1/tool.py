from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage


@tool
def createTool(place: str) -> str:
    """get the weather at a location.and give a two line answer """
    return f"it's sunny in {place}"


# def response():
#     model = init_chat_model("google_genai:gemini-3.5-flash-lite")
#     model_with_tools = model.bind_tools([createTool])
#     ai_msg = model_with_tools.invoke("Whats the weather like in boston")
#
#     results = []
#     for item in ai_msg.tool_calls:
#         print(f"Tool: {item['name']}")
#         print(f"Args: {item['args']}")
#         results.append({"tool": item["name"], "args": item["args"]})
#     results.append(ai_msg)
#
#     return results
def response():
    model = init_chat_model("google_genai:gemini-3.5-flash-lite")
    model_with_tools = model.bind_tools([createTool])

    messages = [HumanMessage(content="Whats the weather like in boston")]

    # Step 1: Model asks to call createTool(place="boston")
    ai_msg = model_with_tools.invoke(messages)
    messages.append(ai_msg)

    # Step 2: Actually run createTool and get "it's sunny in boston"
    for item in ai_msg.tool_calls:
        tool_msg = createTool.invoke(item)
        messages.append(tool_msg)

    # Step 3: Send tool result back so the model generates the final answer
    final_msg = model_with_tools.invoke(messages)
    return {"message_sent_to_aimodel":[messages[0],messages[2]],
        "reply": final_msg.text.strip()}
