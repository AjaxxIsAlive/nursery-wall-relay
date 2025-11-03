# relay_server.py (CORS-enabled vote relay + OBS command forwarder)
from flask import Flask, request
import requests

MAKE_WEBHOOK = "https://hook.us2.make.com/lqg8nc7iibbuxb7f1tqn5m9953piq519"
OBS_BRIDGE = "http://localhost:8020"

app = Flask(__name__)

# Add CORS headers to all responses
@app.after_request
def add_cors_headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return resp

# Handle preflight requests
@app.route("/vote", methods=["OPTIONS"])
def vote_preflight():
    return ("", 204)

# Main vote endpoint
@app.route("/vote", methods=["POST"])
def vote():
    data = request.get_json(silent=True) or {}
    if not data:
        data = request.form.to_dict()

    platform = data.get("platform", "YouTube")
    name     = data.get("name", "anon")
    emotion  = (data.get("emotion") or "").lower()
    tag      = data.get("tag") or (f"#{emotion}" if emotion else "")

    if emotion not in ("hope", "fear", "shame", "love"):
        return ("ignored", 200)

    try:
        r = requests.post(
            MAKE_WEBHOOK,
            data={"platform": platform, "name": name, "emotion": emotion, "tag": tag},
            timeout=5,
        )
        return ("ok", r.status_code)
    except Exception as e:
        return (f"relay error: {e}", 500)

# OBS command forwarder (accessible via Cloudflare)
@app.route("/obs_command", methods=["OPTIONS"])
def obs_command_preflight():
    return ("", 204)

@app.route("/obs_command", methods=["POST"])
def obs_command():
    data = request.get_json(silent=True) or {}
    scene_name = data.get('sceneName', '')
    
    if not scene_name:
        return ("missing sceneName", 400)
    
    try:
        r = requests.post(
            OBS_BRIDGE,
            json={'sceneName': scene_name},
            timeout=5
        )
        return ("ok", r.status_code)
    except Exception as e:
        return (f"obs error: {e}", 500)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8010)