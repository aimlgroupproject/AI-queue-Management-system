import cv2
from ultralytics import YOLO
import config
import numpy as np
from collections import deque

class VideoCamera:
    def __init__(self):
        self.video = cv2.VideoCapture(config.CAMERA_ID)
        self.model = YOLO(config.MODEL_PATH)
        self.current_count = 0
        self.history = deque(maxlen=15) # Smoothing for stable counts

    def __del__(self):
        if self.video.isOpened():
            self.video.release()

    def get_frame(self):
        success, frame = self.video.read()
        if not success:
            return None, 0

        # AI Inference: Detect person (class 0)
        results = self.model(frame, classes=0, conf=config.CONFIDENCE_THRESHOLD, verbose=False)
        
        # Calculate moving average to prevent flickering
        raw_count = len(results[0].boxes)
        self.history.append(raw_count)
        self.current_count = int(np.mean(self.history))
        
        # Draw AI bounding boxes
        annotated_frame = results[0].plot()

        # Encode for Web
        ret, jpeg = cv2.imencode('.jpg', annotated_frame)
        return jpeg.tobytes(), self.current_count