from agent.agent import chat
from security.pii_detector import anonymize_pii

def main():
    while True:
        user_input = input("You: ")

        if user_input == "quit":
            break

        masked_input = anonymize_pii(user_input) 
        response = chat(masked_input)

        print("Agent:", response)

if __name__ == "__main__":
    main()
