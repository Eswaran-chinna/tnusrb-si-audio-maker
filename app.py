from flask import Flask, request, jsonify, send_file
from gtts import gTTS
from io import BytesIO
import re

app = Flask(__name__, static_folder=".", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 300_000

@app.get("/")
def home():
    return app.send_static_file("index.html")

@app.post("/generate")
def generate():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    language = data.get("language", "ta")

    if not text:
        return jsonify(error="Please provide text."), 400
    if len(text) > 45000:
        return jsonify(error="Please keep the text under 45,000 characters."), 413
    if language not in {"ta", "en"}:
        return jsonify(error="Choose Tamil or English."), 400

    try:
        audio = BytesIO()
        gTTS(text=text, lang=language, slow=False).write_to_fp(audio)
        audio.seek(0)
        return send_file(
            audio,
            mimetype="audio/mpeg",
            as_attachment=True,
            download_name="tnusrb-si-revision.mp3"
        )
    except Exception:
        app.logger.exception("Text-to-speech generation failed")
        return jsonify(error="Audio service failed. Check the server internet connection and try again."), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
