from agent.agent import chat

def main():
    while True:
        user_input = input("You: ")

        if user_input == "quit":
            break
            
        response = chat(user_input)
        print("Agent:", response)

if __name__ == "__main__":
    main()
