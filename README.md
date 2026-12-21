# TNUSRB SI Audio Maker

A simple web app for turning pasted TNUSRB SI study notes into downloadable MP3 audio.

## Features
- Tamil and English text-to-speech
- Generates an MP3 download in the browser
- Works as a web app on a phone or tablet

## Run locally
Requires Python 3.10 or newer.

```bash
pip install -r requirements.txt
python app.py
```

Open `http://localhost:10000`.

## Deploy on Render
1. Upload all five project files to a GitHub repository.
2. In Render, choose **New → Web Service** and connect the repository.
3. Select **Docker** as the runtime.
4. Deploy. Render will build the Docker image using the included Dockerfile.
5. Open the Render URL and test with a short paragraph.

## Notes and limitations
- The app uses Google Text-to-Speech (gTTS), which needs an internet connection and an external service.
- Tamil and English are supported in this starter version.
- Paste shorter sections for more reliable generation. The app currently limits input to 45,000 characters.
- Render free services may sleep when idle and take time to wake.
- Do not paste confidential or sensitive information.
