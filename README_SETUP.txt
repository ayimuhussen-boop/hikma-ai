HIKMA AI V8 — starter package

Included:
- HIKMA_AI_V8_Bilingual.html: phone-friendly bilingual chat UI
- hikma_server.py: Python backend starter, API key stays server-side

IMPORTANT:
This package is not yet live-connected to a model. A backend host/runtime and provider configuration are required.
Do not put any API key into the HTML or share it in chat. Provider account/key setup should be done with a trusted adult.

The backend starter expects a Python 3 environment and OpenAI-compatible chat-completions endpoint.
Defaults are configurable through environment variables HIKMA_API_URL, HIKMA_MODEL, and HIKMA_API_KEY.
The server binds to 127.0.0.1:8088, so it is local-only by default.
