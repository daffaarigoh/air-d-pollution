# Air D Pollution

[![CI](https://github.com/daffaarigoh/air-d-pollution/actions/workflows/ci.yml/badge.svg)](https://github.com/daffaarigoh/air-d-pollution/actions/workflows/ci.yml)
![ESP32](https://img.shields.io/badge/ESP32-Arduino-E7352C?logo=espressif&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-MobileNetV2-FF6F00?logo=tensorflow&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B?logo=streamlit&logoColor=white)

**English** · [Bahasa Indonesia](README.id.md)

**An AIoT system that monitors room air with an ESP32 and reminds people to wear a mask when conditions are poor.**

Air D Pollution was the final project of Team 26 at Samsung Innovation Campus 2024. A small sensor box measures
temperature, humidity, and gas levels. A Streamlit dashboard combines those readings with a live camera that checks
whether people are wearing masks. The program had more than 4,300 applicants nationwide, and the project reached the
semifinals.

| Dashboard | Sensor box |
|---|---|
| <img src="docs/dashboard.jpg" alt="Dashboard detecting two people with masks above the live sensor readings" width="440"> | <img src="docs/device.jpg" alt="ESP32 on a breadboard with an MQ135, a DHT11, and a red LED inside a black box" width="330"> |

## How it works

```mermaid
flowchart TB
    subgraph Device["Sensor box (ESP32)"]
        direction TB
        S[DHT11: temperature, humidity<br/>MQ135: gas level] --> E[ESP32 reads the sensors<br/>about once a second]
        E --> L{Outside the<br/>ideal range?}
        L -->|Yes| B[Blink the LED]
    end

    E -->|JSON over WiFi| API[(Flask server<br/>latest readings)]

    subgraph Computer["Dashboard (Streamlit)"]
        direction TB
        C[Camera frame] --> F[Find faces<br/>SSD ResNet-10]
        F --> M[Check for a mask<br/>MobileNetV2]
        M --> N{No mask in most<br/>recent frames?}
        R{Room outside the<br/>ideal range?} -->|Yes| W[Show the room warning]
        W --> A{Both are true?}
        N -->|Yes| A
        A -->|Yes| X[Mask reminder<br/>and alarm sound]
    end

    API --> R
```

The alarm needs two things at once: poor room conditions **and** a face without a mask in most frames from the
last 1.5 seconds. A single wrong prediction does not set it off.

### Ideal range

| Reading | Ideal | Warning shown |
|---|---|---|
| Temperature | 23 to 35 °C | `Suhu rendah` / `Suhu tinggi` |
| Humidity | 50 to 88 % | `Kelembapan udara rendah` / `Kelembapan udara tinggi` |
| Air quality level | below 50 | `Kualitas udara buruk` |

The air quality level is the raw MQ135 signal scaled from 1 to 100, where a higher number means more gas detected. It
is not an official air quality index. Warnings are in Indonesian because the project was made for local communities.

## Hardware

| Part | ESP32 pin | Purpose |
|---|---|---|
| DHT11 | GPIO 19 | Temperature and humidity |
| MQ135 | GPIO 34 (analog) | Gas level |
| LED with a resistor | GPIO 22 | Blinks during a warning |
| Supply pin | GPIO 23 | Held high as a 3.3 V supply |

## Run it

You need Python 3.11, Git, and a webcam. No ESP32? The simulator in step 3 can stand in for it.

**1. Install**

```bash
git clone https://github.com/daffaarigoh/air-d-pollution.git
cd air-d-pollution
python -m venv .venv
```

Activate the environment with `.venv\Scripts\activate` on Windows, or `source .venv/bin/activate` on macOS and Linux.
Then install the packages and download the two models (22 MB):

```bash
pip install -r requirements.txt
python download_models.py
```

**2. Start the server**

```bash
python server.py
```

**3. Send sensor readings**

With the ESP32:

1. In the Arduino IDE, install the ESP32 boards package and the **DHT sensor library** by Adafruit.
2. In `firmware/air_d_pollution`, copy `secrets.example.h` to `secrets.h`. Fill in your WiFi name, its password, and
   the IP address of the computer running the server.
3. Open `air_d_pollution.ino` and upload it.

Without the ESP32, run the simulator in a second terminal. Use `good` or `bad` to choose the room conditions:

```bash
python simulate_sensor.py bad
```

**4. Open the dashboard**

```bash
streamlit run dashboard.py
```

Open http://localhost:8501 and choose **Start Video Stream**.

### Settings

| Environment variable | Default | Purpose |
|---|---|---|
| `SENSOR_URL` | `http://127.0.0.1:5000/` | Address of the Flask server |
| `CAMERA` | `0` | Camera number, or the path to a video file |

## Server API

| Request | Result |
|---|---|
| `POST /` | Stores the latest readings. `temperature`, `humidity`, and `air_quality` must be numbers; `message` is optional. |
| `GET /` | Returns the latest readings, or `{}` before the first one arrives. |

```bash
curl -X POST http://127.0.0.1:5000/ -H "Content-Type: application/json" \
  -d '{"temperature": 31.3, "humidity": 79.0, "air_quality": 8}'
```

## Project structure

| Path | Purpose |
|---|---|
| `firmware/air_d_pollution/` | ESP32 program for the sensors, LED, and WiFi |
| `server.py` | Receives readings and serves the latest one |
| `dashboard.py` | Camera view, readings, and warnings |
| `detector.py` | Face and mask detection |
| `conditions.py` | Ideal ranges and the alarm rule |
| `alarm.py` | Plays and stops the alarm sound |
| `simulate_sensor.py` | Sends sample readings without an ESP32 |
| `download_models.py` | Downloads the models and verifies their checksums |
| `tests/` | Tests for the rules and the server |

## Tests

```bash
pip install -r requirements-dev.txt
pytest
ruff check .
```

GitHub Actions runs these checks and compiles the firmware on every push to `main`.

## Limitations

- This is a student prototype, not a certified air quality or health device.
- The MQ135 is not calibrated, so its level is only useful for comparing conditions in the same place.
- The server keeps only the latest reading, has no history, and has no login. Use it on a trusted local network.
- If the ESP32 disconnects, the dashboard keeps showing its last reading.
- Mask detection accuracy was not measured for this project. Lighting and camera angle affect the result.

## About this repository

This repository brings together the two original project repositories,
[Final_Project_Team_26_SIC](https://github.com/daffaarigoh/Final_Project_Team_26_SIC) and
[dashboard_Air_D_Pollution](https://github.com/daffaarigoh/dashboard_Air_D_Pollution). The code was reorganized, the
settings were moved out of the source files, and the simulator and tests were added in December 2026.

## Credits

- Built by Team 26 at Samsung Innovation Campus 2024. Repository maintained by
  [Muhammad Daffa Arigoh](https://github.com/daffaarigoh).
- The pretrained mask model and the original detection approach come from
  [balajisrinivas/Face-Mask-Detection](https://github.com/balajisrinivas/Face-Mask-Detection), which also has the
  training script. The team did not train this model.
- The face detector is the SSD ResNet-10 model from [OpenCV](https://github.com/opencv/opencv/tree/4.x/samples/dnn/face_detector).
