import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Read API key from environment
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

# Choose a model available on OpenRouter, for example:
# "openrouter/openai/gpt-4o-mini" or any other from their docs.
OPENROUTER_MODEL = "openrouter/openai/gpt-4o-mini"


@app.route("/api/chat", methods=["POST"])
def chat():
    # 1. Check API key
    if not OPENROUTER_API_KEY:
        return jsonify({"error": "OPENROUTER_API_KEY not set on server"}), 500

    # 2. Get user message from JSON body
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    try:
        # 3. Prepare request to OpenRouter
        url = "https://openrouter.ai/api/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            # Optional but recommended per OpenRouter:
            "HTTP-Referer": "http://localhost:5000",  # your site / project URL
            "X-Title": "AI Virtual Assistant Demo",
        }

        payload = {
            "model": OPENROUTER_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a helpful virtual assistant. "
                        "Answer clearly and politely. Keep responses concise."
                    ),
                },
                {"role": "user", "content": user_message},
            ],
        }

        resp = requests.post(url, json=payload, headers=headers, timeout=60)

        # 4. Handle non-200 responses clearly
        if resp.status_code != 200:
            return jsonify(
                {
                    "error": "OpenRouter API error",
                    "status_code": resp.status_code,
                    "details": resp.text,
                }
            ), 500

        result = resp.json()

        # 5. Safely extract the reply
        choices = result.get("choices")
        if not choices or "message" not in choices[0]:
            return jsonify(
                {
                    "error": "Unexpected response format from OpenRouter",
                    "raw": result,
                }
            ), 500

        reply = choices[0]["message"].get("content", "").strip()
        if not reply:
            reply = "I received an empty response from the model."

        return jsonify({"reply": reply})

    except Exception as e:
        # 6. Catch any other unexpected errors
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    # For development; use a proper WSGI server in production
    app.run(host="0.0.0.0", port=5000, debug=True)
