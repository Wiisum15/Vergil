import ollama
from storage import init_db
from tools import TOOLS

def chat_loop():
    """
    Initiates a chat conversation with the user, allowing them to input messages and receive responses from the assistant.
    Ends when user types '/goodbye'.
    """

    # Initialize an empty list to store the conversation history.
    # Messages take format of a dictionary with elements 'role' and 'content'.
    # Roles: 'user', 'assistant', or 'tool' (tool results also carry 'tool_name').
    #
    # Ex: message = {'role': 'user', 'content': 'message content'}
    conversation_history = []
    
    GREEN = '\033[92m'
    RESET = '\033[0m'

    print("Welcome to the Vergil Assistant! Type your message below. Type '/goodbye' to exit the chat.")
    print("------------------------------------------------------------")
    print('\n')
    initial_message = input("User:")

    while initial_message != '/goodbye':
        print('\n')

        conversation_history.append({'role': 'user', 'content': initial_message})
        # Send the conversation history to the assistant.

        sources = []

        response = ollama.chat(model="vergil1.1", messages=conversation_history, tools=list(TOOLS.values()), think="max", keep_alive="30m")
        while response.message.tool_calls is not None:
            # Store the model's tool-call message as-is so it can see what it asked for.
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

        # Print the assistant's response to the console.
        print(f"{GREEN}Vergil:{response.message.content}{RESET}")
        print('\n')


        conversation_history.append({'role': 'assistant', 'content': response.message.content})
        if sources:
            print(f"{GREEN}Vergil: Sources found: {', '.join(sources)}{RESET}")
                        
        initial_message = input("User:")


if __name__ == "__main__":
    init_db()
    chat_loop()