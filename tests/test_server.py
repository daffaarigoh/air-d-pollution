import pytest

from server import create_app

READINGS = {"temperature": 31.3, "humidity": 79.0, "air_quality": 8}


@pytest.fixture
def client():
    return create_app().test_client()


def test_starts_empty(client):
    assert client.get("/").get_json() == {}


def test_returns_the_latest_readings(client):
    client.post("/", json=READINGS)
    client.post("/", json=READINGS | {"air_quality": 60, "message": "Kualitas udara buruk; "})
    assert client.get("/").get_json() == READINGS | {"air_quality": 60, "message": "Kualitas udara buruk; "}


@pytest.mark.parametrize(
    "body", [None, [], {}, READINGS | {"humidity": "wet"}, READINGS | {"air_quality": True}]
)
def test_rejects_incomplete_readings_and_keeps_the_last_good_ones(client, body):
    client.post("/", json=READINGS)
    assert client.post("/", json=body).status_code == 400
    assert client.get("/").get_json()["humidity"] == 79.0
