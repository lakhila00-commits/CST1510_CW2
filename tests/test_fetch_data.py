import pytest
import requests
from fetch_data import download_collision_data


def test_failed_http_request_is_reported(monkeypatch, tmp_path):
    def failed_request(*_, **__):
        raise requests.ConnectionError("offline")
    monkeypatch.setattr("fetch_data.requests.get", failed_request)
    with pytest.raises(RuntimeError, match="Could not download"):
        download_collision_data(destination=tmp_path / "raw.csv")
