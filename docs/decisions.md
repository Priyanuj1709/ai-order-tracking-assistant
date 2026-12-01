# Decision log

| # | Decision | Why | Trade-off / risk |
|---|---|---|---|
| D1 | Llama 3.2 3B via Ollama, run locally | Required by the brief; no customer data leaves the machine | Small model may be unreliable at tool calling; we will measure it |
| D2 | Project and virtual environment on the E: drive, set up from VS Code's terminal | Keeps projects off the system drive | — |
| D3 | `.gitignore` excludes `.venv/` and caches | The environment is rebuilt from requirements.txt; uploading it adds thousands of unnecessary files | — |