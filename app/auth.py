from datetime import timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash  # if you store hashes

auth_bp = Blueprint("auth", __name__)

# Stub user lookup; replace with DB
_FAKE_USER = {"id": 1, "username": "admin", "password_hash": None, "password_plain": "secret"}

@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    username = payload.get("username")
    password = payload.get("password")
    if username != _FAKE_USER["username"]:
        return jsonify({"error": "invalid credentials"}), 401
    # if using hashes:
    # if not check_password_hash(_FAKE_USER["password_hash"], password):
    if password != _FAKE_USER["password_plain"]:
        return jsonify({"error": "invalid credentials"}), 401

    from .config import settings
    token = create_access_token(
        identity={"uid": _FAKE_USER["id"], "u": _FAKE_USER["username"]},
        expires_delta=timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRES_MIN),
    )
    return jsonify({"access_token": token})
