"""Regional Soniox endpoints."""

import pytest

from wyoming_soniox.__main__ import parse_args
from wyoming_soniox.settings import (
    REGIONS,
    STT_URL,
    TTS_MODELS_URL,
    TTS_URL,
    stt_url,
    tts_models_url,
    tts_url,
)

API_KEY = "test-key"


def test_us_endpoints_are_unchanged():
    assert stt_url("us") == STT_URL == "wss://stt-rt.soniox.com/transcribe-websocket"
    assert tts_url("us") == TTS_URL == "wss://tts-rt.soniox.com/tts-websocket"
    assert tts_models_url("us") == TTS_MODELS_URL == "https://api.soniox.com/v1/tts-models"


@pytest.mark.parametrize("region", [r for r in REGIONS if r != "us"])
def test_regional_endpoints(region):
    assert stt_url(region) == f"wss://stt-rt.{region}.soniox.com/transcribe-websocket"
    assert tts_url(region) == f"wss://tts-rt.{region}.soniox.com/tts-websocket"
    assert tts_models_url(region) == f"https://api.{region}.soniox.com/v1/tts-models"


def test_unknown_region_is_rejected():
    with pytest.raises(ValueError, match="Unknown Soniox region"):
        stt_url("xx")


def test_cli_defaults_to_us(monkeypatch):
    monkeypatch.delenv("SONIOX_REGION", raising=False)
    settings = parse_args(["--api-key", API_KEY])
    assert settings.region == "us"
    assert settings.stt.url == STT_URL
    assert settings.tts.url == TTS_URL
    assert settings.tts.models_url == TTS_MODELS_URL


def test_cli_region_sets_every_endpoint(monkeypatch):
    monkeypatch.delenv("SONIOX_REGION", raising=False)
    settings = parse_args(["--api-key", API_KEY, "--region", "eu"])
    assert settings.region == "eu"
    assert settings.stt.url == "wss://stt-rt.eu.soniox.com/transcribe-websocket"
    assert settings.tts.url == "wss://tts-rt.eu.soniox.com/tts-websocket"
    assert settings.tts.models_url == "https://api.eu.soniox.com/v1/tts-models"


def test_region_from_environment(monkeypatch):
    monkeypatch.setenv("SONIOX_REGION", "jp")
    assert parse_args(["--api-key", API_KEY]).stt.url.startswith("wss://stt-rt.jp.soniox.com/")


@pytest.mark.parametrize(
    ("argv", "env"),
    [(["--region", "xx"], None), ([], "xx")],
    ids=["argument", "environment"],
)
def test_cli_rejects_unknown_region(monkeypatch, argv, env):
    if env is None:
        monkeypatch.delenv("SONIOX_REGION", raising=False)
    else:
        monkeypatch.setenv("SONIOX_REGION", env)
    with pytest.raises(SystemExit):
        parse_args(["--api-key", API_KEY, *argv])
