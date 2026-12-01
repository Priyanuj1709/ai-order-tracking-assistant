
import ollama

from tools import TOOL_SCHEMAS

MODEL = "llama3.2:3b"
OPTIONS = {"temperature": 0, "seed": 0}   # temperature 0 = same answer every run

# The system prompt: our standing instructions to the model.
SYSTEM_PROMPT = (
    "You are a customer-support assistant for an online shop. "
    "You can look up orders with the get_order_status tool. "
    "Only call the tool when the customer gives an order number. "
    "If they ask about an order without giving its number, ask them for it. "
    "For greetings or general chat, reply normally without calling any tool. "
    "Never guess or invent order numbers or order details."
)

# The 6 messages from the brief, with what SHOULD happen.
TEST_MESSAGES = [
    ("Where is my order 12345?",       "tool call: 12345"),
    ("When will order 67890 arrive?",  "tool call: 67890"),
    ("Where is my order?",             "NO tool call - ask for the number"),
    ("Track my order 99999",           "tool call: 99999"),
    ("Hello, how are you?",            "NO tool call - friendly reply"),
    ("Check orders 12345 and 67890",   "TWO tool calls: 12345 and 67890"),
]

for message, expected in TEST_MESSAGES:
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ],
        tools=TOOL_SCHEMAS,        # <- this is how the model learns the tool exists
        options=OPTIONS,
    )
    reply = response.message       # the model's answer

    print(f'\nCustomer: "{message}"')
    print(f"  Expected: {expected}")
    if reply.tool_calls:           # a list of tool calls, or None if it chose text
        for call in reply.tool_calls:
            print(f"  Model:    TOOL CALL {call.function.name}({call.function.arguments})")
    else:
        print(f"  Model:    TEXT -> {reply.content}")