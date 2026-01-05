import os
import io
import uuid
import base64
from flask import Flask, request, jsonify
from analyzer.pose_analyzer import analyze_video

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)


@app.route("/", methods=["GET"])
def index():
    return "CricketVision backend is running\n"


@app.route("/upload", methods=["POST"])
def upload_video():
    if "video" not in request.files:
        return jsonify({"error": "no file field 'video'"}), 400

    f = request.files["video"]
    if f.filename == "":
        return jsonify({"error": "empty filename"}), 400

    filename = f"{uuid.uuid4().hex}_{f.filename}"
    path = os.path.join(UPLOAD_DIR, filename)
    f.save(path)

    try:
        result = analyze_video(path)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    # Optionally remove uploaded file to save space
    try:
        os.remove(path)
    except Exception:
        pass

    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
