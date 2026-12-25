"""Repeats the warning sound for as long as it is needed."""

from pathlib import Path

from playsound3 import playsound

SOUND = Path(__file__).parent / "assets" / "alarm.wav"


class Alarm:
    def __init__(self):
        self.playing = None

    def update(self, active):
        if not active:
            self.stop()
        elif self.playing is None or not self.playing.is_alive():
            self.playing = playsound(SOUND, block=False)

    def stop(self):
        if self.playing is not None and self.playing.is_alive():
            self.playing.stop()
        self.playing = None
