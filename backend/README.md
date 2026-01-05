Backend (Flask + OpenCV + MediaPipe)
===================================

Quick start (macOS / Linux / Windows with Python 3.8+)

1. Create and activate a virtual environment

   python -m venv .venv; .venv\Scripts\Activate.ps1  # Windows PowerShell

2. Install dependencies

   pip install -r requirements.txt

3. Run server

   python app.py

The server will listen on `http://0.0.0.0:5000` and expose an `/upload` endpoint that accepts multipart video uploads (field name `video`). It returns JSON with pose metrics and small keyframe images encoded as base64.

Notes
- For production, run behind a production WSGI server and add rate-limiting / authentication.
- MediaPipe provides robust pose landmarks; this analyzer is a starting point and returns sample angles and per-frame landmarks.
