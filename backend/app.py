import os
from datetime import datetime, timezone, timedelta
from functools import wraps

import jwt
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})
socketio = SocketIO(app, cors_allowed_origins="*")

USERNAME = os.environ["AMBULANCE_USERNAME"]
PASSWORD = os.environ["AMBULANCE_PASSWORD"]
JWT_SECRET = os.environ["JWT_SECRET_KEY"]

VALID_STATES = {"idle", "dispatched", "en_route", "arrived", "cancelled", "error"}

ambulance_state = {
    "status": "idle",
    "address": None,
    "caller_name": None,
    "updated_at": datetime.now(timezone.utc).isoformat(),
}


# ── Auth helpers ─────────────────────────────────────────────────────────────

def make_token(username):
    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=8),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing token"}), 401
        token = auth_header.split(" ", 1)[1]
        try:
            jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated


# ── REST endpoints ────────────────────────────────────────────────────────────

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    if data.get("username") != USERNAME or data.get("password") != PASSWORD:
        return jsonify({"error": "Invalid credentials"}), 401
    return jsonify({"token": make_token(data["username"])})


@app.route("/status", methods=["GET"])
@require_auth
def get_status():
    return jsonify(ambulance_state)


@app.route("/call", methods=["POST"])
@require_auth
def call_ambulance():
    data = request.get_json(silent=True) or {}
    address = data.get("address", "").strip()
    caller_name = data.get("caller_name", "").strip()
    if not address:
        return jsonify({"error": "address is required"}), 400

    _set_state("dispatched", address=address, caller_name=caller_name)
    return jsonify({"message": "Ambulance dispatched", "state": ambulance_state})


@app.route("/cancel", methods=["POST"])
@require_auth
def cancel():
    if ambulance_state["status"] not in {"dispatched", "en_route"}:
        return jsonify({"error": "Nothing to cancel"}), 400
    _set_state("cancelled")
    return jsonify({"message": "Call cancelled", "state": ambulance_state})


@app.route("/update-state", methods=["POST"])
@require_auth
def update_state():
    data = request.get_json(silent=True) or {}
    new_status = data.get("status", "")
    if new_status not in VALID_STATES:
        return jsonify({"error": f"Invalid status. Must be one of {sorted(VALID_STATES)}"}), 400
    _set_state(new_status)
    return jsonify({"message": "State updated", "state": ambulance_state})


# ── Firmware endpoints (no JWT — M4 can't handle tokens) ─────────────────────

@app.route("/ambulance/command", methods=["GET"])
def ambulance_command():
    """Firmware polls this to receive dispatch commands."""
    return jsonify({
        "command": ambulance_state["status"],
        "address": ambulance_state["address"] or "",
    })


@app.route("/ambulance/status", methods=["POST"])
def ambulance_status():
    """Firmware posts its current state here."""
    data = request.get_json(silent=True) or {}
    new_status = data.get("status", "")
    if new_status not in VALID_STATES:
        return jsonify({"error": "Invalid status"}), 400
    _set_state(new_status)
    return jsonify({"message": "State updated", "state": ambulance_state})


# ── State machine ─────────────────────────────────────────────────────────────

def _set_state(status, address=None, caller_name=None):
    ambulance_state["status"] = status
    ambulance_state["updated_at"] = datetime.now(timezone.utc).isoformat()
    if address is not None:
        ambulance_state["address"] = address
    if caller_name is not None:
        ambulance_state["caller_name"] = caller_name
    if status in {"idle", "cancelled", "error"}:
        ambulance_state["address"] = None
        ambulance_state["caller_name"] = None

    socketio.emit("ambulance_update", ambulance_state)


# ── WebSocket ─────────────────────────────────────────────────────────────────

@socketio.on("connect")
def on_connect():
    emit("ambulance_update", ambulance_state)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5001, debug=True)
 