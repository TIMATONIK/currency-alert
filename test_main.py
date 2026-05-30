import json
import os
import pytest
from unittest.mock import patch, MagicMock

from main import check_alert, save_rates, load_last_rates, get_rates


def test_check_alert_true():
    old = {"USD": 80.0, "EUR": 90.0}
    new = {"USD": 82.0, "EUR": 90.0}
    alerts = check_alert(old, new, threshold=2.0)
    assert len(alerts) == 1
    assert "USD" in alerts[0]


def test_check_alert_false():
    old = {"USD": 80.0, "EUR": 90.0}
    new = {"USD": 80.5, "EUR": 90.3}
    alerts = check_alert(old, new, threshold=2.0)
    assert alerts == []


def test_check_alert_zero_division():
    old = {"USD": 0.0, "EUR": 90.0}
    new = {"USD": 82.0, "EUR": 90.0}
    # USD пропускается из-за деления на ноль, EUR не превышает порог
    alerts = check_alert(old, new, threshold=2.0)
    assert all("USD" not in a for a in alerts)


def test_save_and_load_rates(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    rates = {"USD": 85.12, "EUR": 93.45}
    save_rates(rates)
    loaded = load_last_rates()
    assert loaded == rates


def test_get_rates_structure():
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "Valute": {
            "USD": {"Value": 85.0},
            "EUR": {"Value": 93.0},
        }
    }
    with patch("main.requests.get", return_value=mock_response) as mock_get:
        rates = get_rates()
        mock_get.assert_called_once()
    assert "USD" in rates
    assert "EUR" in rates
    assert rates["USD"] == 85.0
    assert rates["EUR"] == 93.0
