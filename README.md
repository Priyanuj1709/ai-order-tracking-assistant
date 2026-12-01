# AI Order Tracking Assistant (Tool Calling)

An assistant that answers customer questions about order status and delivery dates
by calling a (mock) order system through **tool calling**, using Llama 3.2 3B
running locally with Ollama. It must never invent order information.

## Status
Work in progress.

## Requirements covered
| Customer input | Expected behaviour | Status |
|---|---|---|
| "Where is my order 12345?" | Retrieve and communicate order status | ⏳ |
| "When will order 67890 arrive?" | Retrieve the estimated delivery date | ⏳ |
| "Where is my order?" | Ask for the order number | ⏳ |
| "Track my order 99999" | Handle a nonexistent order | ⏳ |
| "Hello, how are you?" | Respond without calling a tool | ⏳ |
| "Check orders 12345 and 67890" | Retrieve information for both orders | ⏳ |

## Setup (Windows, VS Code terminal)
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ollama pull llama3.2:3b