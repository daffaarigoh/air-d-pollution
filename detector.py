"""Finds faces in a frame and predicts whether each one wears a mask."""

from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.models import load_model

MODELS = Path(__file__).parent / "models"
INPUT_SIZE = (224, 224)
FACE_MEAN = (104.0, 177.0, 123.0)
MIN_FACE_CONFIDENCE = 0.5


class Face(NamedTuple):
    box: tuple[int, int, int, int]
    has_mask: bool
    confidence: float


class MaskDetector:
    def __init__(self):
        self.faces = cv2.dnn.readNet(
            str(MODELS / "face_detector.prototxt"), str(MODELS / "face_detector.caffemodel")
        )
        self.masks = load_model(MODELS / "mask_detector.h5", compile=False)

    def find_faces(self, frame):
        """Returns the box of each face, cut off at the edges of the frame."""
        height, width = frame.shape[:2]
        self.faces.setInput(cv2.dnn.blobFromImage(frame, 1.0, INPUT_SIZE, FACE_MEAN))
        boxes = []
        for detection in self.faces.forward()[0, 0]:
            if detection[2] <= MIN_FACE_CONFIDENCE:
                continue
            left, top, right, bottom = (detection[3:7] * [width, height, width, height]).astype(int)
            left, top = max(0, left), max(0, top)
            right, bottom = min(width - 1, right), min(height - 1, bottom)
            if right > left and bottom > top:
                boxes.append((int(left), int(top), int(right), int(bottom)))
        return boxes

    def detect(self, frame):
        boxes = self.find_faces(frame)
        if not boxes:
            return []
        crops = [
            cv2.resize(cv2.cvtColor(frame[top:bottom, left:right], cv2.COLOR_BGR2RGB), INPUT_SIZE)
            for left, top, right, bottom in boxes
        ]
        scores = self.masks.predict_on_batch(preprocess_input(np.array(crops, dtype="float32")))
        return [
            Face(box, bool(mask > no_mask), float(max(mask, no_mask)))
            for box, (mask, no_mask) in zip(boxes, scores, strict=True)
        ]
