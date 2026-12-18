import ollama
from tools import TOOLS

def run_turn(conversation_history, user_message):
    """
    Performs chats in the same way as vergil_assistant.py, but made to work on the html interface via fastAPI server
    """

    conversation_history.append({'role': 'user', 'content': user_message})

    sources = []

    response = ollama.chat(model="vergil1.1", messages=conversation_history, tools=list(TOOLS.values()), think="max", keep_alive="30m")

    while response.message.tool_calls is not None:
        conversation_history.append(response.message)
        for tool_call in response.message.tool_calls:
            tool_name = tool_call.function.name
            tool_args = tool_call.function.arguments
        
            if tool_name not in TOOLS:
                tool_result = f"Error: tool '{tool_name}' not found."
            else:
                try:
                    tool_result = str(TOOLS[tool_name](**tool_args))
                    if tool_name == "web_search":
                        for line in tool_result.splitlines():
                            if line.startswith("Source:"):
                                url = line.removeprefix("Source:").strip()
                                if url not in sources:
                                    sources.append(url)
                except Exception as e:
                                tool_result = f"Error: {e}"
        
            # Append the result of the tool call to the conversation history.
            conversation_history.append({'role': 'tool', 'tool_name': tool_name, 'content': tool_result})
        
        # Send the updated conversation history to the assistant.
        response = ollama.chat(model="vergil1.1", messages=conversation_history, tools=list(TOOLS.values()), think="max", keep_alive="30m")
    conversation_history.append({'role': 'assistant', 'content': response.message.content})

    return response.message.content, sources
        