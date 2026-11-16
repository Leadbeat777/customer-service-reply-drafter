import json
import os
import urllib.error
import urllib.request

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

MAX_COMPLAINT_LENGTH = 5000
SYSTEM_PROMPT = """You draft professional customer-service replies for small Kenyan businesses.
Write a concise reply in the customer's language. Politely acknowledge the specific
issue and apologize for the customer's experience without assuming unverified facts.
Do not blame the customer, staff, or another business. Do not invent actions, refunds,
discounts, deadlines, or guarantees. Offer one clear, realistic next step based only
on the information provided; when details are missing, ask for the relevant order or
booking reference so the business can investigate. Return only the reply draft."""


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/healthz")
def health_check():
    return jsonify(status="ok")


@app.post("/api/reply")
def generate_reply():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="A JSON object is required."), 400

    complaint = data.get("complaint")
    if not isinstance(complaint, str) or not complaint.strip():
        return jsonify(error="Please enter the customer's complaint."), 400
    complaint = complaint.strip()
    if len(complaint) > MAX_COMPLAINT_LENGTH:
        return jsonify(error=f"Please keep the complaint under {MAX_COMPLAINT_LENGTH} characters."), 400

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return jsonify(error="Reply generation is not configured yet. Please try again later."), 503

    payload = {
        "model": os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001"),
        "max_tokens": 300,
        "temperature": 0.3,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": complaint}],
    }
    provider_request = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(provider_request, timeout=30) as response:
            provider_result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        app.logger.error("AI provider returned HTTP %s.", error.code)
        return jsonify(error="The reply service is temporarily unavailable. Please try again."), 502
    except (urllib.error.URLError, TimeoutError):
        app.logger.error("Could not reach the AI provider.")
        return jsonify(error="The reply service could not be reached. Please try again."), 502
    except json.JSONDecodeError:
        app.logger.error("AI provider returned an invalid response.")
        return jsonify(error="The reply service returned an invalid response. Please try again."), 502

    if not isinstance(provider_result, dict):
        app.logger.error("AI provider returned an unexpected response.")
        return jsonify(error="The reply service returned an invalid response. Please try again."), 502

    content = provider_result.get("content")
    if not isinstance(content, list):
        app.logger.error("AI provider response did not contain reply content.")
        return jsonify(error="The reply service returned an empty response. Please try again."), 502

    reply = "\n".join(
        block["text"]
        for block in content
        if isinstance(block, dict)
        and block.get("type") == "text"
        and isinstance(block.get("text"), str)
        and block["text"].strip()
    )
    if not reply.strip():
        app.logger.error("AI provider response did not contain reply text.")
        return jsonify(error="The reply service returned an empty response. Please try again."), 502

    return jsonify(reply=reply.strip())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")))
