from __future__ import annotations
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
BRIEFS_FILE = DATA_DIR / "briefs.jsonl"
app = Flask(__name__, static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

@app.get("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")

@app.get("/api/status")
def api_status():
    return jsonify(status="ok", service="Kontur",
                   ai_configured=bool(os.getenv("OPENROUTER_API_KEY")))

@app.post("/api/brief")
def create_brief():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Ожидается JSON-объект."), 400
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    message = str(payload.get("message", "")).strip()
    if not name or len(name) > 80:
        return jsonify(error="Укажите имя (до 80 символов)."), 400
    if not email or len(email) > 120 or "@" not in email:
        return jsonify(error="Укажите корректный email."), 400
    if not message or len(message) > 2000:
        return jsonify(error="Опишите задачу (до 2000 символов)."), 400
    record = {"created_at": datetime.now(timezone.utc).isoformat(),
              "name": name, "email": email, "message": message}
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with BRIEFS_FILE.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\\n")
    return jsonify(ok=True, message="Заявка сохранена. Спасибо за обращение!")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8765, debug=False)
