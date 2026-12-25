import pytest

from conditions import MaskHistory, room_warnings
from simulate_sensor import SCENARIOS

IDEAL = {"temperature": 28.0, "humidity": 70.0, "air_quality": 8}


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        ({}, []),
        ({"temperature": 23.0, "humidity": 50.0, "air_quality": 49}, []),
        ({"temperature": 35.0, "humidity": 88.0}, []),
        ({"temperature": 22.9}, ["Suhu rendah"]),
        ({"temperature": 35.1}, ["Suhu tinggi"]),
        ({"humidity": 49.9}, ["Kelembapan udara rendah"]),
        ({"humidity": 88.1}, ["Kelembapan udara tinggi"]),
        ({"air_quality": 50}, ["Kualitas udara buruk"]),
        ({"temperature": 36, "air_quality": 80}, ["Suhu tinggi", "Kualitas udara buruk"]),
    ],
)
def test_warns_only_outside_the_ideal_range(change, expected):
    assert room_warnings(IDEAL | change) == expected


def test_missing_readings_give_no_warnings():
    assert room_warnings({}) == []


def test_simulated_scenarios_match_their_names():
    assert room_warnings(SCENARIOS["good"]) == []
    assert room_warnings(SCENARIOS["bad"])


@pytest.mark.parametrize("fps", [2, 10, 30])
def test_no_mask_is_confirmed_quickly_at_any_frame_rate(fps):
    history = MaskHistory()
    masked = [history.add(False, frame / fps) for frame in range(5 * fps)]
    unmasked = [history.add(True, 5 + frame / fps) for frame in range(3 * fps)]
    assert not any(masked)
    assert not unmasked[0]
    assert unmasked.index(True) / fps <= 1.5


def test_one_wrong_frame_does_not_count_as_no_mask():
    history = MaskHistory()
    assert not any(history.add(frame == 10, frame / 10) for frame in range(20))
    assert not MaskHistory().add(True, 0)
