import cv2
import mediapipe as mp
import numpy as np
import base64
from PIL import Image
import io

mp_pose = mp.solutions.pose


def _to_b64_image(frame):
    # frame is BGR (OpenCV) -> convert to JPG base64
    _, buf = cv2.imencode('.jpg', frame)
    b64 = base64.b64encode(buf).decode('ascii')
    return b64


def _angle(a, b, c):
    # angle at point b given 3 points (x,y)
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    ba = a - b
    bc = c - b
    cosine = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-8)
    cosine = np.clip(cosine, -1.0, 1.0)
    return float(np.degrees(np.arccos(cosine)))


def analyze_video(path, sample_rate=5, max_frames=600):
    """
    Analyze the given video file and return JSON-friendly metrics.

    - sample_rate: process every Nth frame (speed/accuracy tradeoff)
    - max_frames: protective cap
    """
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise RuntimeError("cannot open video")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    mp_ctx = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

    frame_idx = 0
    processed = 0
    results = {
        "fps": fps,
        "frames": [],
        "summary": {}
    }

    elbows = []
    knees = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_idx += 1
        if frame_idx % sample_rate != 0:
            continue

        # protective cap
        if processed >= max_frames:
            break

        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        res = mp_ctx.process(rgb)

        entry = {"frame_index": frame_idx, "timestamp_s": frame_idx / fps}

        if res.pose_landmarks:
            lm = res.pose_landmarks.landmark
            # helper to get (x,y) in pixel coords
            def P(ix):
                return (lm[ix].x * w, lm[ix].y * h)

            # landmark indices (MediaPipe):
            # 11 left_shoulder, 12 right_shoulder, 13 left_elbow, 14 right_elbow, 15 left_wrist, 16 right_wrist
            # 23 left_hip, 24 right_hip, 25 left_knee, 26 right_knee, 27 left_ankle, 28 right_ankle

            left_shoulder = P(11)
            right_shoulder = P(12)
            left_elbow = P(13)
            right_elbow = P(14)
            left_wrist = P(15)
            right_wrist = P(16)
            left_hip = P(23)
            right_hip = P(24)
            left_knee = P(25)
            right_knee = P(26)

            # compute elbow angles
            left_elbow_angle = _angle(left_shoulder, left_elbow, left_wrist)
            right_elbow_angle = _angle(right_shoulder, right_elbow, right_wrist)

            # knee angles
            left_knee_angle = _angle(left_hip, left_knee, P(27))
            right_knee_angle = _angle(right_hip, right_knee, P(28))

            # shoulder tilt (simple): angle between shoulders and horizontal
            shoulder_vec = np.array(right_shoulder) - np.array(left_shoulder)
            shoulder_tilt = float(np.degrees(np.arctan2(shoulder_vec[1], shoulder_vec[0])))

            entry["landmarks"] = {
                "left_elbow_angle": left_elbow_angle,
                "right_elbow_angle": right_elbow_angle,
                "left_knee_angle": left_knee_angle,
                "right_knee_angle": right_knee_angle,
                "shoulder_tilt_deg": shoulder_tilt
            }

            elbows.append((left_elbow_angle + right_elbow_angle) / 2.0)
            knees.append((left_knee_angle + right_knee_angle) / 2.0)

            # annotate a small keyframe for debugging
            annotated = frame.copy()
            for lm_pt in lm:
                cx = int(lm_pt.x * w)
                cy = int(lm_pt.y * h)
                cv2.circle(annotated, (cx, cy), 2, (0, 255, 0), -1)

            entry["keyframe_b64"] = _to_b64_image(annotated)
        else:
            entry["landmarks"] = None

        results["frames"].append(entry)
        processed += 1

    cap.release()
    mp_ctx.close()

    # simple summary metrics
    def _safe_stats(arr):
        if not arr:
            return {"count": 0}
        arr = np.array(arr)
        return {"count": int(arr.size), "mean": float(arr.mean()), "min": float(arr.min()), "max": float(arr.max())}

    results["summary"]["elbow_angles"] = _safe_stats(elbows)
    results["summary"]["knee_angles"] = _safe_stats(knees)

    return results
