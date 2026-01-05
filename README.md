CricketVision — Cricket form analysis (iOS + CV backend)

Overview
-
This repository contains a prototype for an iOS app that records cricket batting/bowling videos and a Python backend that analyzes form using OpenCV + MediaPipe pose estimation. The mobile app uploads video to the backend; the backend returns pose-based metrics and diagnostic images.

Contents
-
- `backend/` — Flask server, video processing, and pose analysis (OpenCV + MediaPipe)
- `ios/CricketVisionApp/` — Minimal SwiftUI example showing video capture and upload

Notes
-
- Analyzing video on-device for iOS requires integrating MediaPipe/MLKit or converting the analyzer to CoreML; this prototype uses a backend server for simplicity.
- iOS build must be done on macOS with Xcode 13+.

Start
-
1. Backend: follow `backend/README.md` to create a Python virtualenv, install requirements, and run the server.
2. iOS: open `ios/CricketVisionApp` in Xcode, add the Swift files to an Xcode project/target, then run on a device/simulator (simulator can't access camera for live capture — use video picker).
