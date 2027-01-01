from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage


@tool
def getWeather(place: str) -> str:
    """get the weather at a location.and give a two line answer """
    return f"it's sunny in {place}"


def response():
    model = init_chat_model("google_genai:gemini-3.5-flash-lite")
    model_with_tools = model.bind_tools([getWeather])
    ai_msg = model_with_tools.invoke("Whats the weather like in boston")

    results = []
    for item in ai_msg.tool_calls:
        # print(f"Tool: {item['name']}")
        # print(f"Args: {item['args']}")
        results.append({"tool": item["name"], "args": item["args"]})
    results.append(ai_msg)
    return toolExecution(model_with_tools)

# def response():
#     model = init_chat_model("google_genai:gemini-3.5-flash-lite")
#     model_with_tools = model.bind_tools([createTool])
#
#     messages = [HumanMessage(content="Whats the weather like in boston")]
#
#     # Step 1: Model asks to call createTool(place="boston")
#     ai_msg = model_with_tools.invoke(messages)
#     messages.append(ai_msg)
#
#     # Step 2: Actually run createTool and get "it's sunny in boston"
#     for item in ai_msg.tool_calls:
#         tool_msg = createTool.invoke(item)
#         messages.append(tool_msg)
#
#     # Step 3: Send tool result back so the model generates the final answer
#     final_msg = model_with_tools.invoke(messages)



def toolExecution(model_with_tools):
    messages=[{"role":"user","content":"what the weather like in Jorhat"}]
    ai_msg = model_with_tools.invoke(messages)
    messages.append(ai_msg)
    for items in ai_msg.tool_calls:
        tool_result = getWeather.invoke(items)
        messages.append(tool_result)

    final_response=model_with_tools.invoke(messages)
    return final_response.content[0]["text"]
