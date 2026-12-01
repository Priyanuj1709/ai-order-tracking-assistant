"""the full assistant loop."""
import json
import re

import ollama

from tools import TOOL_SCHEMAS, execute_tool_call

MODEL = "llama3.2:3b"
OPTIONS = {"temperature": 0, "seed": 0}

SYSTEM_PROMPT = (
    "You are a friendly customer-support assistant for an online shop. "
    "You can look up orders with the get_order_status tool. "
    "Only call the tool when the customer gives an order number. "
    "If they ask about an order without giving its number, ask for their 5-digit order number. "
    "For greetings or general chat, reply normally without calling any tool. "
    "When you receive tool results, answer ONLY from those results: never guess or invent "
    "order numbers, statuses, dates or items. If a result has ok=false, explain the problem "
    "politely, for example that the order could not be found."
)


NO_NUMBER_NOTE = (
    "The customer has not given an order number in this conversation. "
    "Do not state any order status, date or item. If they are asking about an order, "
    "politely ask for their 5-digit order number; otherwise just reply to what they said."
)

ORDER_NUMBER_PATTERN = re.compile(r"\b\d{5}\b")   # exactly 5 digits, as a whole word


class OrderAssistant:

    def __init__(self):
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    def customer_order_ids(self) -> set[str]:
        ids = set()
        for message in self.messages:
            if message["role"] == "user":
                ids.update(ORDER_NUMBER_PATTERN.findall(message["content"]))
        return ids

    def ask(self, customer_text: str) -> dict:
        self.messages.append({"role": "user", "content": customer_text})
        trace = {"tool_calls": [], "blocked": [], "results": []}

        decision = ollama.chat(model=MODEL, messages=self.messages,
                               tools=TOOL_SCHEMAS, options=OPTIONS).message

        if not decision.tool_calls:
            reply = decision.content                    
        else:
            allowed_ids = self.customer_order_ids()
            tool_messages, ran_any = [], False

            for call in decision.tool_calls:
                name = call.function.name
                args = call.function.arguments or {}
                requested = str(args.get("order_id", "")).strip().lstrip("#")
                trace["tool_calls"].append({"name": name, "arguments": args})

                
                if requested in allowed_ids:
                    result = execute_tool_call(name, args)   
                    ran_any = True
                else:
                    result = {"ok": False, "error_type": "order_id_not_from_customer",
                              "message": "This order number was not given by the customer, "
                                         "so it was not looked up."}
                    trace["blocked"].append({"name": name, "arguments": args})

                trace["results"].append(result)
                tool_messages.append({"role": "tool", "tool_name": name,
                                      "content": json.dumps(result)})

            if ran_any:
               
                self.messages.append(decision)
                self.messages.extend(tool_messages)
                final = ollama.chat(model=MODEL, messages=self.messages, options=OPTIONS)
            else:
                
                final = ollama.chat(model=MODEL, options=OPTIONS,
                                    messages=self.messages + [{"role": "system",
                                                               "content": NO_NUMBER_NOTE}])
            reply = final.message.content

        self.messages.append({"role": "assistant", "content": reply})
        trace["reply"] = reply
        return trace


def show(customer_text: str, trace: dict) -> None:
    """Print one exchange in a readable way."""
    print(f"\nCustomer:  {customer_text}")
    for call in trace["tool_calls"]:
        status = "BLOCKED" if call in trace["blocked"] else "ran"
        print(f"  tool:     {call['name']}({call['arguments']})  [{status}]")
    print(f"Assistant: {trace['reply']}")


if __name__ == "__main__":
    print("=== The 6 required scenarios (each a new conversation) ===")
    for text in ["Where is my order 12345?", "When will order 67890 arrive?",
                 "Where is my order?", "Track my order 99999",
                 "Hello, how are you?", "Check orders 12345 and 67890"]:
        bot = OrderAssistant()          # fresh conversation for each scenario
        show(text, bot.ask(text))

    print("\n=== Bonus: a two-message conversation ===")
    bot = OrderAssistant()              # the SAME assistant for both messages
    for text in ["Where is my order?", "Oh sorry, it's 13579"]:
        show(text, bot.ask(text))