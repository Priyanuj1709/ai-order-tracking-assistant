
import sys

from assistant import OrderAssistant


def main():
    debug = "--debug" in sys.argv          # sys.argv = the words typed after "python"
    bot = OrderAssistant()
    print("Order tracking assistant. Try: 'Where is my order 12345?'")
    print("Type 'new' for a new conversation, or 'quit' to exit.\n")

    while True:                            # keep chatting until the user quits
        try:
            text = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):   # Ctrl+C or Ctrl+Z: exit politely
            print()
            break

        if not text:
            continue                       # empty line: just ask again
        if text.lower() in {"quit", "exit", "bye"}:
            print("Assistant: Goodbye!")
            break
        if text.lower() == "new":
            bot = OrderAssistant()         # fresh memory for a new customer
            print("(new conversation)\n")
            continue

        try:
            trace = bot.ask(text)
        except Exception as error:         # e.g. Ollama isn't running
            print("Assistant: Sorry, I'm having technical trouble right now. "
                  f"Please try again shortly. ({type(error).__name__})\n")
            continue

        if debug:
            for call in trace["tool_calls"]:
                status = "BLOCKED" if call in trace["blocked"] else "ran"
                print(f"   [tool]  {call['name']}({call['arguments']}) {status}")
            if trace["grounding_problems"]:
                print(f"   [check] failed {trace['grounding_problems']} -> template used")
        print(f"Assistant: {trace['reply']}\n")


if __name__ == "__main__":
    main()