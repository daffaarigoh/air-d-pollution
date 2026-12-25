"""Keeps the latest sensor readings: the ESP32 posts them, the dashboard reads them."""

from flask import Flask, jsonify, request

FIELDS = ("temperature", "humidity", "air_quality")


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def create_app():
    app = Flask(__name__)
    latest = {}

    @app.post("/")
    def update_readings():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not all(is_number(data.get(field)) for field in FIELDS):
            return jsonify(error=f"Expected numbers for: {', '.join(FIELDS)}"), 400
        latest.update({field: data[field] for field in FIELDS}, message=str(data.get("message", "")))
        return jsonify(latest)

    @app.get("/")
    def read_readings():
        return jsonify(latest)

    return app


if __name__ == "__main__":
    # Listens on every interface so the ESP32 can reach it over WiFi.
    create_app().run(host="0.0.0.0", port=5000)
