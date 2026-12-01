# AI Order Tracking Assistant (Tool Calling)

A customer-support assistant that answers questions about order status and delivery dates
by calling an order system through **tool calling**, using **Llama 3.2 3B running locally
with Ollama**. Its central rule: **never invent order information.**

## Requirements: all met and covered by automated tests

| Customer input | Expected behaviour | Status | Test |
|---|---|---|---|
| "Where is my order 12345?" | Retrieve and communicate order status | ✅ | `test_order_status_is_retrieved` |
| "When will order 67890 arrive?" | Retrieve the estimated delivery date | ✅ | `test_delivery_date_is_retrieved` |
| "Where is my order?" | Ask for the order number | ✅ | `test_missing_order_number_asks_for_it` |
| "Track my order 99999" | Handle a nonexistent order | ✅ | `test_nonexistent_order_is_handled` |
| "Hello, how are you?" | Respond without calling a tool | ✅ | `test_greeting_needs_no_tool` |
| "Check orders 12345 and 67890" | Retrieve information for both orders | ✅ | `test_two_orders_are_both_retrieved` |
| Bonus: order number given in a follow-up message | Remember context | ✅ | `test_order_number_given_in_a_follow_up_message` |

**35 tests:** 28 unit tests (validation, tool, grounding checker; no LLM needed) + 7 end-to-end scenario tests.

## Example conversation

    You: Where is my order?
    Assistant: I'd be happy to help you with your order. Can you please provide your
               5-digit order number so I can look into it for you?
    You: Oh sorry, it's 13579
    Assistant: Your order number is 13579. The current status of your order is
               "out_for_delivery". We estimate that it will be delivered on December 1, 2026.

## How it works

    Customer message
          │
    ① Llama 3.2 decides: answer directly, or request get_order_status(order_id)?
          │
    ② Safeguard: was this order number written by the CUSTOMER? If not, blocked.
          │
    ③ Pydantic validates the argument → mock order database lookup
          │
    ④ Results go back to Llama 3.2, which writes the reply
          │
    ⑤ Grounding check: numbers, dates, status and claims compared with the data.
       If anything doesn't match → a safe reply built from the data is used instead.

## Layers of protection against fabricated information

| Layer | What it stops | Evidence |
|---|---|---|
| Tool registry | Running any function except `get_order_status` | `test_unknown_tool_is_refused` |
| Order number must come from the customer | Invented arguments. The model produced `'null'`, `{}` and `'00000'` | Experiments 1–2 |
| Pydantic argument validation | Malformed order numbers (`ABC12`, `1234`, …) | `test_invalid_order_ids_are_rejected` |
| Tool never crashes | Errors become clear results the model can explain | `test_wrong_argument_name_does_not_crash` |
| Answer-time instruction | Ignoring tool results | Experiment 2 → 3 |
| Grounding check + template fallback | Real data misused, e.g. *"shipped on 2026-12-04"* (a delivery date presented as a shipping date) | Experiment 3 → 4, `test_grounding.py` |

## Results across experiments

| Experiment | Behaviours correct | Replies grounded |
|---|---|---|
| 1. Prompt only (decisions only) | 4 / 6 | – |
| 2. Full loop + customer-number safeguard | 5 / 7 | 7 / 7 (2 incomplete) |
| 3. + answer-time instruction, system-message fix | 7 / 7 | 5 / 7 |
| 4. + code grounding check with template fallback | **7 / 7** | **7 / 7** |

**Key lesson:** prompt instructions alone were not enough. The model called tools for a greeting,
invented order numbers, and misattributed dates despite being told not to. Reliability came from
**checks enforced in code**. Details: [docs/experiments.md](docs/experiments.md) ·
Decisions: [docs/decisions.md](docs/decisions.md)

## How to run (Windows, VS Code terminal)

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ollama pull llama3.2:3b

    python src/chat.py --debug        # chat with the assistant (shows tool calls)
    pytest -v -m "not llm"            # fast tests, no model needed
    pytest -v                         # all tests, including the 7 scenarios

## Project structure

    src/
      orders_db.py         mock order database + Pydantic Order model
      tools.py             get_order_status tool, argument validation, tool registry
      assistant.py         the assistant loop and customer-number safeguard
      grounding.py         reply checker and safe template fallback
      chat.py              interactive terminal chat
      first_tool_call.py   Experiment 1 (model decisions only)
    tests/                 unit and scenario tests (pytest)
    docs/                  decision log and experiment results

## Limitations

- Mock database with 5 orders; a real system would replace `find_order()` only.
- The grounding checker is rule-based and English-only; unusual phrasings could slip through or
  trigger a (safe) fallback.
- One round of tool calls per message; conversation memory lasts only while the program runs.
- Order numbers must be exactly 5 digits; tested at temperature 0 on one machine (RTX 4060 laptop GPU).

## Possible next steps

- Connect to a real order API instead of the mock database.
- Log how often the template fallback is used, as a live quality metric.
- Test on a larger set of reworded customer messages, and compare a larger model.