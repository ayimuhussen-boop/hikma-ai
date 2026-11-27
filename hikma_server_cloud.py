#!/usr/bin/env python3
"""HIKMA V8 backend for cloud hosting. Keep API keys in environment variables."""
import json
import os
import urllib.request
import urllib.error
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

API_URL = os.environ.get(
    "HIKMA_API_URL",
    "https://api.groq.com/openai/v1/chat/completions"
)
MODEL = os.environ.get("HIKMA_MODEL", "llama-3.3-70b-versatile")
KEY = os.environ.get("HIKMA_API_KEY", "")


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.reply(200, {"status": "ok", "service": "HIKMA"})
            return
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404)
            return

        if not KEY:
            self.reply(503, {
                "error": "Backend is running, but AI provider configuration is not set."
            })
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(size))
            user = (data.get("message") or "").strip()
            if not user:
                self.reply(400, {"error": "Message is empty"})
                return

            system = (
                "You are Hikma, a helpful bilingual Amharic and English assistant. "
                "Reply in the language the user used. Keep answers concise and friendly."
            )
            payload = {
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}
                ],
                "temperature": 0.7
            }
            request = urllib.request.Request(
                API_URL,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": "Bearer " + KEY,
                    "Content-Type": "application/json"
                },
                method="POST"
            )
            with urllib.request.urlopen(request, timeout=45) as response:
                result = json.loads(response.read().decode("utf-8"))

            answer = result.get("choices", [{}])[0].get("message", {}).get("content", "")
            self.reply(200, {"reply": answer})

        except urllib.error.HTTPError as error:
            self.reply(502, {"error": "AI provider returned HTTP " + str(error.code)})
        except Exception as error:
            self.reply(500, {"error": str(error)[:180]})

    def reply(self, status, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    host = "0.0.0.0"
    port = int(os.environ.get("PORT", "10000"))
    print(f"HIKMA server listening on {host}:{port}")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
