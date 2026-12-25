"""Sends sample readings to the server, to try the project without an ESP32."""

import argparse
import random
import time

import requests

SCENARIOS = {
    "good": {"temperature": 28.0, "humidity": 70.0, "air_quality": 8},
    "bad": {"temperature": 36.5, "humidity": 70.0, "air_quality": 72},
}


def sample(scenario):
    base = SCENARIOS[scenario]
    return {
        "temperature": round(base["temperature"] + random.uniform(-0.5, 0.5), 1),
        "humidity": round(base["humidity"] + random.uniform(-2, 2), 1),
        "air_quality": base["air_quality"] + random.randint(-2, 2),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=SCENARIOS, nargs="?", default="good")
    parser.add_argument("--url", default="http://127.0.0.1:5000/")
    args = parser.parse_args()

    print(f"Sending '{args.scenario}' readings to {args.url}. Press Ctrl+C to stop.")
    try:
        while True:
            readings = sample(args.scenario)
            requests.post(args.url, json=readings, timeout=5).raise_for_status()
            print(readings)
            time.sleep(1)
    except KeyboardInterrupt:
        pass
