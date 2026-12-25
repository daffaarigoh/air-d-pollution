"""Decides which warnings to show and when the alarm should sound."""

from collections import deque

# Keep these limits in step with the firmware.
MIN_TEMPERATURE, MAX_TEMPERATURE = 23.0, 35.0
MIN_HUMIDITY, MAX_HUMIDITY = 50.0, 88.0
BAD_AIR_LEVEL = 50


def room_warnings(readings):
    """Returns the warnings, in Indonesian, for readings outside the ideal range."""
    warnings = []
    temperature = readings.get("temperature")
    humidity = readings.get("humidity")
    air_quality = readings.get("air_quality")

    if temperature is not None:
        if temperature < MIN_TEMPERATURE:
            warnings.append("Suhu rendah")
        elif temperature > MAX_TEMPERATURE:
            warnings.append("Suhu tinggi")
    if humidity is not None:
        if humidity < MIN_HUMIDITY:
            warnings.append("Kelembapan udara rendah")
        elif humidity > MAX_HUMIDITY:
            warnings.append("Kelembapan udara tinggi")
    if air_quality is not None and air_quality >= BAD_AIR_LEVEL:
        warnings.append("Kualitas udara buruk")
    return warnings


class MaskHistory:
    """Looks at the last moments together, so one wrong prediction cannot start the alarm.

    Uses time instead of a frame count, because the frame rate depends on the computer.
    """

    def __init__(self, seconds=1.5, min_frames=3):
        self.seconds = seconds
        self.min_frames = min_frames
        self.recent = deque()

    def add(self, someone_without_mask, now):
        """Records a frame. True when most recent frames show a face without a mask."""
        self.recent.append((now, bool(someone_without_mask)))
        while len(self.recent) > self.min_frames and now - self.recent[0][0] > self.seconds:
            self.recent.popleft()
        without_mask = sum(flag for _, flag in self.recent)
        return len(self.recent) >= self.min_frames and without_mask / len(self.recent) > 0.5
