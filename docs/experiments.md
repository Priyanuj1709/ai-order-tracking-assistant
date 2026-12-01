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

| Customer message | Tool calls | Behaviour correct? | Facts grounded? | Notes |
|---|---|---|---|---|
| Where is my order 12345? | 12345 ran | ✅ | ✅ | Correct status and date |
| When will order 67890 arrive? | 67890 ran | ✅ | ✅ | |
| Where is my order? | '00000' BLOCKED | ✅ | ✅ | Model invented '00000', a valid-looking ID that Pydantic would accept; caught by the customer-number check. Reply starts with a stray "assistant" |
| Track my order 99999 | 99999 ran | ⚠️ partial | ✅ | Asks for "the correct" number but never says the order was not found |
| Hello, how are you? | 'null' BLOCKED | ✅ | ✅ | Stray "assistant" at the start |
| Check orders 12345 and 67890 | 12345 ran, 67890 ran | ❌ | ✅ (no facts given) | Ignored both results: "Can I help you with either of these orders?" |
| Where is my order? → "it's 13579" | '00000' BLOCKED, then 13579 ran | ✅ | ✅ | Remembered context across messages |

**Result:** 5 of 7 behaviours fully correct (1 partial, 1 failed); 7 of 7 replies contain no invented facts.
**Bugs found:** (1) a system message added at the END of the conversation makes Llama 3.2 print a stray
"assistant" header; (2) the model does not reliably use tool results without an explicit instruction
at answer time.

## Experiment 3 – After fixing the end-of-conversation system message and adding an answer-time instruction
| Customer message | Behaviour correct? | Facts grounded? | Notes |
|---|---|---|---|
| Where is my order 12345? | ✅ | ❌ | "was shipped on 2026-12-04": the delivery date presented as a shipping date (no ship date exists in the data) |
| When will order 67890 arrive? | ✅ | ✅ | |
| Where is my order? | ✅ | ✅ | '00000' blocked again; asks for the number |
| Track my order 99999 | ✅ | ✅ | Now says the order could not be found |
| Hello, how are you? | ✅ | ✅ | No stray "assistant" |
| Check orders 12345 and 67890 | ✅ | ❌ | Both orders covered, but the same "shipped on 2026-12-04" error |
| Where is my order? → "it's 13579" | ✅ | ✅ | Shows the raw status "out_for_delivery" (cosmetic) |

**Result:** 7 of 7 behaviours correct; 5 of 7 replies fully grounded.
**Finding:** the model can misattribute a REAL date to the wrong event. A check that only asks
"is this date in the data?" would not catch it.

## Experiment 4 – With code-based grounding check and template fallback (Step 6)
| Customer message | Behaviour correct? | Final reply grounded? | Check result |
|---|---|---|---|
| Where is my order 12345? | ✅ | ✅ | FAILED ("claims a shipping date") → template used |
| When will order 67890 arrive? | ✅ | ✅ | passed (LLM reply kept) |
| Where is my order? | ✅ | ✅ | passed; '00000' blocked |
| Track my order 99999 | ✅ | ✅ | passed |
| Hello, how are you? | ✅ | ✅ | passed |
| Check orders 12345 and 67890 | ✅ | ✅ | FAILED ("claims a shipping date") → template used |
| Where is my order? → "it's 13579" | ✅ | ✅ | passed |

**Result:** 7 of 7 behaviours correct, 7 of 7 final replies grounded (2 via template fallback).

### Progress across experiments
| Experiment | Behaviours correct | Replies grounded |
|---|---|---|
| 1 – prompt only (decisions only) | 4 / 6 | – |
| 2 – full loop + customer-number safeguard | 5 / 7 | 7 / 7 (but 2 replies incomplete) |
| 3 – + answer-time instruction, system-message fix | 7 / 7 | 5 / 7 |
| 4 – + code grounding check with template fallback | **7 / 7** | **7 / 7** |