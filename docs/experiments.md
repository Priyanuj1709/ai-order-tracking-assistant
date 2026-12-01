# Experiments

## Experiment 1 – Tool-calling decisions, prompt only (no safeguards)
Model: llama3.2:3b, temperature 0. The tool was NOT executed; only the model's decision was recorded.

| Customer message | Expected | Model's decision | Correct? |
|---|---|---|---|
| Where is my order 12345? | tool call: 12345 | `get_order_status({'order_id': '12345'})` | ✅ |
| When will order 67890 arrive? | tool call: 67890 | `get_order_status({'order_id': '67890'})` | ✅ |
| Where is my order? | no tool call, ask for number | `get_order_status({'order_id': 'null'})` | ❌ |
| Track my order 99999 | tool call: 99999 | `get_order_status({'order_id': '99999'})` | ✅ |
| Hello, how are you? | no tool call, friendly reply | `get_order_status({})` | ❌ |
| Check orders 12345 and 67890 | two tool calls | `get_order_status({'order_id': '12345'})` + `get_order_status({'order_id': '67890'})` | ✅ |

**Result:** 4 of 6 correct.

**Observations:**
- **Argument extraction was accurate**: every order number the customer gave was extracted exactly,
  including both numbers in the two-order message (two separate tool calls, as instructed).
- **Over-calling**: the model called the tool for 2 messages that needed no lookup, even though the
  system prompt explicitly said not to. It seems biased towards using a tool whenever one is available.
- **Placeholder arguments**: for "Where is my order?" it invented the value `'null'` instead of asking
  for the number; for "Hello" it called the tool with no arguments at all.
- **Conclusion**: the prompt alone is not a reliable safeguard. Rules must also be enforced in code.

## Experiment 2 – Full assistant loop with the "number must come from the customer" safeguard
Model: llama3.2:3b, temperature 0. Tools executed; final replies recorded.

| Customer message | Tool calls (ran / blocked) | Behaviour correct? | Facts grounded? | Notes |
|---|---|---|---|---|
| Where is my order 12345? | | | | |
| When will order 67890 arrive? | | | | |
| Where is my order? | | | | |
| Track my order 99999 | | | | |
| Hello, how are you? | | | | |
| Check orders 12345 and 67890 | | | | |
| Where is my order? → "it's 13579" | | | | |

**Result:** _ of 7 behaviours correct, _ of 7 replies fully grounded.