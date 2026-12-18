from storage import init_db
from vergil_agent import run_turn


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

        sources = []

        response, sources = run_turn(conversation_history, initial_message)
        # Print the assistant's response to the console.
        print(f"{GREEN}Vergil:{response}{RESET}")
        print('\n')


        if sources:
            print(f"{GREEN}Vergil: Sources found: {', '.join(sources)}{RESET}")
                        
        initial_message = input("User:")


if __name__ == "__main__":
    init_db()
    chat_loop()