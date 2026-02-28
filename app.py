from flask import Flask, request, jsonify
import os
import logging
from collections import deque

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

RELAY_SECRET = os.environ.get("RELAY_SECRET", "")
MAX_QUEUE = 500

signal_queue = deque(maxlen=MAX_QUEUE)

@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "status": "Krabbekloen Trading Relay 🦀",
        "ok": True,
        "queue": len(signal_queue)
    })

@app.route("/trading", methods=["POST"])
def trading_webhook():
    secret = request.args.get("secret", "")
    if RELAY_SECRET and secret != RELAY_SECRET:
        logging.warning("Ugyldig secret mottatt")
        return jsonify({"error": "Unauthorized"}), 401
    try:
        payload = request.get_json(force=True)
    except Exception:
        payload = {"raw": request.get_data(as_text=True)}
    logging.info(f"Trading alert mottatt: {payload}")
    signal_queue.append(payload)
    return jsonify({"ok": True, "received": payload, "queueSize": len(signal_queue)}), 200

@app.route("/poll", methods=["GET"])
def poll():
    secret = request.args.get("secret", "")
    if RELAY_SECRET and secret != RELAY_SECRET:
        return jsonify({"error": "Unauthorized"}), 401
    signals = list(signal_queue)
    signal_queue.clear()
    return jsonify({"ok": True, "signals": signals, "count": len(signals)})

@app.route("/peek", methods=["GET"])
def peek():
    secret = request.args.get("secret", "")
    if RELAY_SECRET and secret != RELAY_SECRET:
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify({"ok": True, "signals": list(signal_queue), "count": len(signal_queue)})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
