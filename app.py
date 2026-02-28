from flask import Flask, request, jsonify
import requests
import os
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# OpenClaw webhook config
OPENCLAW_URL = os.environ.get("OPENCLAW_URL", "")
OPENCLAW_TOKEN = os.environ.get("OPENCLAW_TOKEN", "")
RELAY_SECRET = os.environ.get("RELAY_SECRET", "")

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "Krabbekloen Trading Relay 🦀", "ok": True})

@app.route("/trading", methods=["POST"])
def trading_webhook():
    # Sjekk relay secret fra TradingView URL-parameter
    secret = request.args.get("secret", "")
    if RELAY_SECRET and secret != RELAY_SECRET:
        logging.warning("Ugyldig secret mottatt")
        return jsonify({"error": "Unauthorized"}), 401

    # Hent payload fra TradingView
    try:
        payload = request.get_json(force=True)
    except Exception:
        payload = {"raw": request.get_data(as_text=True)}

    logging.info(f"Trading alert mottatt: {payload}")

    # Videresend til OpenClaw
    if OPENCLAW_URL and OPENCLAW_TOKEN:
        try:
            message = f"[Trading Alert] {payload}"
            response = requests.post(
                f"{OPENCLAW_URL}/hooks/agent",
                headers={
                    "Authorization": f"Bearer {OPENCLAW_TOKEN}",
                    "Content-Type": "application/json"
                },
                json={
                    "message": message,
                    "name": "TradingView",
                    "deliver": True,
                    "channel": "last"
                },
                timeout=10
            )
            logging.info(f"OpenClaw respons: {response.status_code}")
        except Exception as e:
            logging.error(f"Feil ved videresending til OpenClaw: {e}")

    return jsonify({"ok": True, "received": payload}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
