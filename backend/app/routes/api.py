from flask import Blueprint, jsonify

api = Blueprint("api", __name__, url_prefix="/api")

@api.get("/status")
def status():
    return jsonify({
        "ok": True,
        "service": "Heroverse API"
    })
