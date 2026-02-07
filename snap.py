from flask import Flask, render_template_string, request, jsonify
import base64
import os
from datetime import datetime

app = Flask(__name__)

# Directory to save captured images (optional)
UPLOAD_FOLDER = 'captured_images'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def index():
    # Serve the HTML page (embedded as a string for simplicity)
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Snapchat New Filter</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background-color: #202124;
                color: white;
                margin: 0;
                padding: 0;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 100vh;
            }
            .meet-container {
                width: 80%;
                max-width: 1200px;
                text-align: center;
            }
            .video-section {
                margin-bottom: 20px;
            }
            video {
                width: 100%;
                max-width: 600px;
                border-radius: 10px;
                border: 2px solid #34a853;
            }
            .controls {
                margin-top: 20px;
            }
            button {
                background-color: #4285f4;
                color: white;
                border: none;
                padding: 10px 20px;
                margin: 5px;
                border-radius: 5px;
                cursor: pointer;
                font-size: 16px;
            }
            button:hover {
                background-color: #3367d6;
            }
            canvas {
                display: none; /* Hidden until capture */
                margin-top: 20px;
                border: 2px solid #ea4335;
                border-radius: 10px;
            }
            .captured-image {
                margin-top: 20px;
            }
            img {
                max-width: 300px;
                border-radius: 10px;
            }
            .footer {
                margin-top: 20px;
                font-size: 14px;
                color: #9aa0a6;
            }
        </style>
    </head>
    <body>
        <div class="meet-container">
            <h1>Snapchat New Filter</h1>
            <p>Welcome to the one of the webpage of Snapchat. A new awsome filter is available to enhance your picture attraction.</p>
            <div class="video-section">
                <video id="video" autoplay></video>
            </div>
            <div class="controls">
                <button id="start-camera">Give Camera Access</button>
                <button id="capture">Capture Picture</button>
            </div>
            <canvas id="canvas"></canvas>
            <div class="captured-image" id="captured-image"></div>
        </div>
        <div class="footer">
            <p>This is a simulation of Snapchat new filter. Images which are captured will kept safe without showing to anybody. This webpage is full of sexurity. Your data is private here..</p>
        </div>

        <script>
            const video = document.getElementById('video');
            const canvas = document.getElementById('canvas');
            const capturedImageDiv = document.getElementById('captured-image');
            const startCameraBtn = document.getElementById('start-camera');
            const captureBtn = document.getElementById('capture');
            let stream;

            // Start camera
            startCameraBtn.addEventListener('click', async () => {
                try {
                    stream = await navigator.mediaDevices.getUserMedia({ video: true });
                    video.srcObject = stream;
                    startCameraBtn.disabled = true;
                    captureBtn.disabled = false;
                } catch (err) {
                    alert('Camera access denied or unavailable: ' + err.message);
                }
            });

            // Capture picture
            captureBtn.addEventListener('click', () => {
                if (!stream) return;
                const context = canvas.getContext('2d');
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                context.drawImage(video, 0, 0);
                
                // Convert to base64 and display
                const imageData = canvas.toDataURL('image/png');
                const img = document.createElement('img');
                img.src = imageData;
                capturedImageDiv.innerHTML = '<p>Captured Image:</p>';
                capturedImageDiv.appendChild(img);
                
                // Send to server (optional)
                fetch('/upload', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ image: imageData })
                }).then(response => response.json()).then(data => {
                    console.log('Image saved:', data);
                });
            });
        </script>
    </body>
    </html>
    """
    return render_template_string(html_content)

@app.route('/upload', methods=['POST'])
def upload():
    data = request.get_json()
    if 'image' in data:
        # Decode and save the image (optional)
        image_data = data['image'].split(',')[1]  # Remove data URL prefix
        image_bytes = base64.b64decode(image_data)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{UPLOAD_FOLDER}/capture_{timestamp}.png"
        with open(filename, 'wb') as f:
            f.write(image_bytes)
        return jsonify({'message': f'Image saved as {filename}'})
    return jsonify({'error': 'No image data'}), 400

if __name__ == '__main__':
    app.run(debug=True)

