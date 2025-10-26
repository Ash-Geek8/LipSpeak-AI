from flask import Flask, render_template, request, redirect, url_for, Response
import os
from werkzeug.utils import secure_filename
import cv2

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = os.path.join('static', 'uploads')
REFERENCE_FOLDER = os.path.join('static', 'reference_videos')
MISTAKE_FOLDER = os.path.join('static', 'mistakes')
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['REFERENCE_FOLDER'] = REFERENCE_FOLDER
app.config['MISTAKE_FOLDER'] = MISTAKE_FOLDER

# Ensure folders exist
for folder in [UPLOAD_FOLDER, REFERENCE_FOLDER, MISTAKE_FOLDER]:
    os.makedirs(folder, exist_ok=True)

# Helper: Check file extension
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Live webcam feed generator
def gen_video_feed():
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')
    cap.release()

# Routes
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/search')
def search():
    videos = os.listdir(app.config['REFERENCE_FOLDER'])
    return render_template('search.html', videos=videos)

@app.route('/practice', methods=['GET', 'POST'])
def practice():
    videos = os.listdir(app.config['REFERENCE_FOLDER'])
    return render_template('practice.html', videos=videos)

@app.route('/record/<reference_video_name>', methods=['GET', 'POST'])
def record(reference_video_name):
    if request.method == 'POST':
        file = request.files.get('video')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

            # Simulated mistake detection
            detected_mistakes = []
            for mistake in ['mistake1.mp4', 'mistake2.mp4']:
                mistake_path = os.path.join(app.config['MISTAKE_FOLDER'], mistake)
                open(mistake_path, 'a').close()
                detected_mistakes.append(f'mistakes/{mistake}')

            return render_template('result.html',
                                   video_path=f'uploads/{filename}',
                                   reference_video_name=reference_video_name,
                                   mistake_videos=detected_mistakes)

    return render_template('record.html', reference_video_name=reference_video_name)

@app.route('/video_feed')
def video_feed():
    return Response(gen_video_feed(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/upload/<reference_video_name>', methods=['GET', 'POST'])
def upload(reference_video_name):
    if request.method == 'POST':
        file = request.files.get('video')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

            # Simulated mistake detection
            detected_mistakes = []
            for mistake in ['mistake1.mp4', 'mistake2.mp4']:
                mistake_path = os.path.join(app.config['MISTAKE_FOLDER'], mistake)
                open(mistake_path, 'a').close()
                detected_mistakes.append(f'mistakes/{mistake}')

            return render_template('result.html',
                                   video_path=f'uploads/{filename}',
                                   reference_video_name=reference_video_name,
                                   mistake_videos=detected_mistakes)
        else:
            return "Invalid file type", 400

    return render_template('upload.html', reference_video_name=reference_video_name)

if __name__ == '__main__':
    app.run(debug=True)
