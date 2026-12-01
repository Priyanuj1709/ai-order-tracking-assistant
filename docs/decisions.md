# Decision log

| # | Decision | Why | Trade-off / risk |
|---|---|---|---|
| D1 | Llama 3.2 3B via Ollama, run locally | Required by the brief; no customer data leaves the machine | Small model may be unreliable at tool calling; we will measure it |
| D2 | Project and virtual environment on the E: drive, set up from VS Code's terminal | Keeps projects off the system drive | — |
| D3 | `.gitignore` excludes `.venv/` and caches | The environment is rebuilt from requirements.txt; uploading it adds thousands of unnecessary files | — |
| D4 | Mock order database: 5 hard-coded orders, validated with a Pydantic `Order` model | No real system available; validation guarantees the data the assistant reads is well-formed | Small, static data; a real system would replace `find_order()` only |
| D5 | Order IDs are 5-digit strings, not integers | IDs are labels (no maths on them) and could have leading zeros | — |
| D6 | Order 99999 deliberately absent | Needed to test the "nonexistent order" requirement | — |
