# Decision log

| # | Decision | Why | Trade-off / risk |
|---|---|---|---|
| D1 | Llama 3.2 3B via Ollama, run locally | Required by the brief; no customer data leaves the machine | Small model may be unreliable at tool calling; we will measure it |
| D2 | Project and virtual environment on the E: drive, set up from VS Code's terminal | Keeps projects off the system drive | — |
| D3 | `.gitignore` excludes `.venv/` and caches | The environment is rebuilt from requirements.txt; uploading it adds thousands of unnecessary files | — |
| D4 | Mock order database: 5 hard-coded orders, validated with a Pydantic `Order` model | No real system available; validation guarantees the data the assistant reads is well-formed | Small, static data; a real system would replace `find_order()` only |
| D5 | Order IDs are 5-digit strings, not integers | IDs are labels (no maths on them) and could have leading zeros | — |
| D6 | Order 99999 deliberately absent | Needed to test the "nonexistent order" requirement | — |
| D7 | Separate Pydantic model (`OrderLookupArgs`) validates the LLM's tool arguments | The LLM's output is untrusted input; it must be checked before touching the database | — |
| D8 | Tidy up harmless variations (spaces, leading "#", number vs text) but reject anything else | `#12345` clearly means 12345; guessing at unclear input could return the wrong customer's order | Some unusual but valid formats may be rejected |
| D9 | Tool always returns a result dict (`ok`, `error_type`, `message`), never raises | Errors become information the LLM can explain politely; the conversation never crashes | — |
| D10 | Tool registry: only listed functions can be executed | The LLM cannot trigger arbitrary code | — |
| D11 | One order number per tool call; several orders = several calls | Simpler validation; standard pattern | A 3B model may not reliably make multiple calls; tested in Steps 4–5 |
| D12 | Safeguard: run a tool call only if its order number appears in the customer's own messages | Stops invented arguments ('null', {}, or a real-looking number) whatever the prompt says | A customer typing the number in an unusual form (e.g. "12 345") would be asked again |
| D13 | When every tool call is blocked, ask the model again with no tools + a "no number given" note | Handles greetings and missing numbers without a hard-coded reply | Relies on the model not inventing details in that reply; checked in Step 6 |
| D14 | One round of tool calls, then a final answer with tools switched off | Prevents endless tool loops; enough for this task | Can't chain multiple lookups in one turn |
| D15 | The assistant is a class holding the conversation | A customer can give the number in a follow-up message | Memory is only kept while the program runs |
| D16 | Extra instructions are merged into the first system message, never appended at the end | An end-of-conversation system message made Llama 3.2 print a stray "assistant" header (Experiment 2) | — |
| D17 | Explicit answer-time instruction (ANSWER_NOTE) after tool results | Without it the model ignored results for two orders and didn't say 99999 was not found (Experiment 2) | Prompt-based; Step 6 adds a code check |
| D18 | Code-based grounding check on every reply (order numbers, dates, unsupported claims, wrong status, completeness) | Experiment 3: the model attached a real date to the wrong event ("shipped on 2026-12-04"); prompts alone don't prevent this | Rule-based: can miss unusual phrasings; status check only when ≤1 order |
| D19 | If the check fails, replace the reply with a template built from the data | Guarantees no fabricated information reaches the customer | Template wording is plainer than the LLM's |
| D20 | Checker is deliberately strict | A false alarm only costs style; a missed error costs customer trust | Some correct replies will be replaced |
| D21 | Unit tests (tool, validation, grounding, template) run without the LLM | Fast, deterministic proof that the safeguards work | — |
| D22 | Scenario tests check behaviour and facts, not exact wording | The model's phrasing varies between runs; what matters is the right tool, the right numbers and dates, and grounding | LLM tests are slower and could occasionally fail if the model's behaviour changes |
| D23 | Terminal chat app with optional --debug view; any runtime error shown as a polite message | Lets a reviewer try the assistant; a customer never sees a crash | Terminal only, no web interface |