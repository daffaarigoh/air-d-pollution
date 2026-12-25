"""Streamlit dashboard: live camera, mask detection, sensor readings, and the alarm."""

import os
import time

import cv2
import requests
import streamlit as st

from alarm import Alarm
from conditions import MaskHistory, room_warnings
from detector import MODELS, MaskDetector

SENSOR_URL = os.getenv("SENSOR_URL", "http://127.0.0.1:5000/")
CAMERA = os.getenv("CAMERA", "0")  # Camera number, or the path to a video file
FRAME_WIDTH = 800
SENSOR_INTERVAL = 1.0  # Seconds between sensor requests

GREEN, RED, WHITE = (0, 255, 0), (0, 0, 255), (255, 255, 255)


@st.cache_resource(show_spinner="Loading the models...")
def load_detector():
    return MaskDetector()


def fetch_readings():
    """Returns the latest readings, or None when the server cannot be reached."""
    try:
        response = requests.get(SENSOR_URL, timeout=1)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


def write(frame, text, position, color, scale=0.75):
    cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, scale, color, 2)


def draw(frame, faces, readings, warnings):
    for face in faces:
        left, top, right, bottom = face.box
        color = GREEN if face.has_mask else RED
        label = "Mask" if face.has_mask else "No Mask"
        write(frame, f"{label}: {face.confidence:.2%}", (left, max(15, top - 10)), color, 0.45)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

    temperature, humidity, air_quality = (
        readings.get(field, "N/A") for field in ("temperature", "humidity", "air_quality")
    )
    summary = f"Temp: {temperature} C, Humidity: {humidity} %, Air Quality: {air_quality}"
    write(frame, summary, (10, frame.shape[0] - 10), WHITE, 0.65)
    for line, warning in enumerate(warnings, start=1):
        write(frame, warning, (10, 30 * line), RED)


def stream():
    detector = load_detector()
    camera = cv2.VideoCapture(int(CAMERA) if CAMERA.isdigit() else CAMERA)
    alarm = Alarm()
    history = MaskHistory()
    status, picture = st.empty(), st.empty()
    readings, next_request = {}, 0.0

    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                st.error("Unable to read a frame from the camera.")
                return
            height, width = frame.shape[:2]
            frame = cv2.resize(frame, (FRAME_WIDTH, round(height * FRAME_WIDTH / width)))

            if time.monotonic() >= next_request:
                latest = fetch_readings()
                readings = latest or {}
                if latest is None:
                    status.warning(f"No sensor server at {SENSOR_URL}")
                elif not latest:
                    status.info("Waiting for the first sensor readings")
                else:
                    status.empty()
                next_request = time.monotonic() + SENSOR_INTERVAL

            faces = detector.detect(frame)
            no_mask = history.add(any(not face.has_mask for face in faces), time.monotonic())
            warnings = room_warnings(readings)
            alert = bool(warnings) and no_mask
            if alert:
                warnings.append("Harap menggunakan masker")
            alarm.update(alert)

            draw(frame, faces, readings, warnings)
            picture.image(frame, channels="BGR")
    finally:
        # Also runs when Streamlit stops this script after a button click.
        alarm.stop()
        camera.release()


def toggle():
    st.session_state.streaming = not st.session_state.streaming


st.set_page_config(page_title="Air D Pollution")
st.title("Air D Pollution")
st.write("Monitoring air quality and mask usage in real-time.")

st.session_state.setdefault("streaming", False)
if not (MODELS / "mask_detector.h5").exists():
    st.error("The models are missing. Run `python download_models.py` first.")
    st.stop()

st.button("Stop Video Stream" if st.session_state.streaming else "Start Video Stream", on_click=toggle)
if st.session_state.streaming:
    stream()
