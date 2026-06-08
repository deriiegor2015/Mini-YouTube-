from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import os
import cv2  # OpenCV для визначення тривалості відео

app = Flask(__name__)
VIDEO_FOLDER = "video"
SHORTS_FOLDER = "shorts"
os.makedirs(VIDEO_FOLDER, exist_ok=True)
os.makedirs(SHORTS_FOLDER, exist_ok=True)

def get_video_duration(path):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return 0
    frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    if fps > 0:
        return frames / fps
    return 0

@app.route("/")
def index():
    videos = os.listdir(VIDEO_FOLDER)
    shorts = os.listdir(SHORTS_FOLDER)
    return render_template("index.html", videos=videos, shorts=shorts)

@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return redirect(url_for("index"))
    file = request.files["file"]
    if file.filename != "":
        temp_path = os.path.join("temp_" + file.filename)
        file.save(temp_path)

        duration = get_video_duration(temp_path)
        if duration <= 60:  # якщо менше або рівно 60 секунд → Shorts
            save_path = os.path.join(SHORTS_FOLDER, file.filename)
        else:
            save_path = os.path.join(VIDEO_FOLDER, file.filename)

        os.rename(temp_path, save_path)
    return redirect(url_for("index"))

@app.route("/video/<filename>")
def serve_video(filename):
    return send_from_directory(VIDEO_FOLDER, filename)

@app.route("/shorts/<filename>")
def serve_shorts(filename):
    return send_from_directory(SHORTS_FOLDER, filename)

if __name__ == "__main__":
    app.run(debug=True)
