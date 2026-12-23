import json
import logging
import os
import time
from datetime import datetime, timezone
from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics

STUDENT_NAME = os.getenv("STUDENT_NAME", "Jamal Abdelnasir Hammad Ahmed")
STUDENT_ID = os.getenv("STUDENT_ID", "20232022057")
LOG_FILE = os.getenv("LOG_FILE", "app.log")


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "student_name": STUDENT_NAME,
            "student_id": STUDENT_ID,
        })


def setup_logger():
    logger = logging.getLogger("notes_api")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formatter = JsonFormatter()

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    try:
        log_dir = os.path.dirname(LOG_FILE)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)
        file_handler = logging.FileHandler(LOG_FILE)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except OSError:
        pass

    return logger


logger = setup_logger()
app = Flask(__name__)
metrics = PrometheusMetrics(app)

notes = [
    {"id": 1, "title": "ESOF401 Project", "content": "Docker, CI/CD, Prometheus, Grafana, Loki"}
]
next_id = 2


@app.route("/", methods=["GET"])
def home():
    logger.info("Root endpoint accessed")
    return jsonify({
        "service": "ESOF401 Notes API",
        "student_name": STUDENT_NAME,
        "student_id": STUDENT_ID,
        "endpoints": ["/health", "/notes", "/error-test", "/metrics"],
    })


@app.route("/health", methods=["GET"])
def health():
    logger.info("Health check passed")
    return jsonify({
        "status": "healthy",
        "student_name": STUDENT_NAME,
        "student_id": STUDENT_ID,
    }), 200


@app.route("/notes", methods=["GET"])
def get_notes():
    logger.info(f"Retrieved {len(notes)} notes")
    return jsonify({"count": len(notes), "notes": notes}), 200


@app.route("/notes", methods=["POST"])
def create_note():
    global next_id
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    content = (data.get("content") or "").strip()

    if not title:
        logger.warning("POST /notes rejected: missing 'title' field")
        return jsonify({"error": "Field 'title' is required"}), 400

    note = {"id": next_id, "title": title, "content": content}
    notes.append(note)
    next_id += 1
    logger.info(f"Created note id={note['id']} title='{title}'")
    return jsonify(note), 201


@app.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    global notes
    if not any(n["id"] == note_id for n in notes):
        logger.warning(f"DELETE /notes/{note_id}: note not found")
        return jsonify({"error": "Note not found"}), 404

    notes = [n for n in notes if n["id"] != note_id]
    logger.info(f"Deleted note id={note_id}")
    return jsonify({"deleted": note_id}), 200


@app.route("/error-test", methods=["GET"])
def error_test():
    if request.args.get("slow") == "1":
        logger.warning("Simulating slow request (0.6s delay)")
        time.sleep(0.6)
    logger.error("Simulated internal server error triggered via /error-test")
    return jsonify({"error": "Simulated server failure for observability demo"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
