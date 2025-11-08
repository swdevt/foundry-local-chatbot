from flask import Flask, request, jsonify, Response
import urllib.request
import json
import logging
import os

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# foundry local endpoint
FOUNDRY_API_URL = "http://localhost:50334/v1/chat/completions"

@app.route("/")
def home():
    """Serve the chat interface"""
    html_path = os.path.join(os.path.dirname(__file__), "index.html")
    if not os.path.exists(html_path):
        return "<h3>index.html not found</h3>", 404
    return open(html_path).read(), 200, {"Content-Type": "text/html"}

@app.route("/health")
def health():
    return jsonify({"status": "healthy", "service": "Foundry Local API"})

# non-streaming chat 
@app.route("/chat", methods=["POST"])
def chat():
    """Non-streaming chat"""
    try:
        data = request.get_json()
        message = data.get("message")
        model = data.get("model", "qwen2.5-0.5b-instruct-cuda-gpu:3")

        if not message:
            return jsonify({"error": "Message is required"}), 400

        payload = {
            "model": model,
            "messages": [{"role": "user", "content": message}],
            "max_tokens": data.get("max_tokens", 500),
            "temperature": data.get("temperature", 0.7)
        }

        req = urllib.request.Request(
            FOUNDRY_API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(req) as res:
            result = json.loads(res.read().decode("utf-8"))

        return jsonify({
            "model": model,
            "response": result["choices"][0]["message"]["content"]
        })

    except Exception as e:
        logger.error(f"Error in /chat: {e}")
        return jsonify({"error": str(e)}), 500

# streaming chat 
@app.route("/chat/stream", methods=["POST"])
def chat_stream():
    """Streaming chat using SSE"""
    try:
        data = request.get_json()
        message = data.get("message")
        model = data.get("model", "qwen2.5-0.5b-instruct-cuda-gpu:3")

        if not message:
            return jsonify({"error": "Message is required"}), 400

        payload = {
            "model": model,
            "messages": [{"role": "user", "content": message}],
            "stream": True
        }

        req = urllib.request.Request(
            FOUNDRY_API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        def generate():
            try:
                with urllib.request.urlopen(req) as res:
                    for line in res:
                        line = line.decode("utf-8").strip()
                        if line.startswith("data: "):
                            chunk = line.replace("data: ", "")
                            if chunk == "[DONE]":
                                yield "data: [DONE]\n\n"
                                break
                            try:
                                parsed = json.loads(chunk)
                                delta = parsed["choices"][0]["delta"].get("content")
                                if delta:
                                    yield f"data: {json.dumps({'token': delta})}\n\n"
                            except Exception:
                                continue
            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)})}\n\n"

        return Response(generate(), mimetype="text/event-stream")

    except Exception as e:
        logger.error(f"Error in /chat/stream: {e}")
        return jsonify({"error": str(e)}), 500

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404

if __name__ == "__main__":
    print("Foundry Local Chat Server running at http://localhost:5000")
    print("  GET  /           → Web chat UI")
    print("  GET  /health     → Health check")
    print("  POST /chat       → Single response")
    print("  POST /chat/stream→ Streaming SSE response")
    app.run(host="0.0.0.0", port=5000, debug=True)
