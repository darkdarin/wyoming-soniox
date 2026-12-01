"""Server settings shared by CLI and handlers."""

from dataclasses import dataclass, field

# https://docs.soniox.com/stt/concepts/supported-languages
STT_LANGUAGES = [
    "af", "ar", "az", "be", "bg", "bn", "bs", "ca", "cs", "cy", "da", "de", "el", "en", "es", "et",
    "eu", "fa", "fi", "fr", "gl", "gu", "he", "hi", "hr", "hu", "id", "it", "ja", "kk", "kn", "ko",
    "lt", "lv", "mk", "ml", "mr", "ms", "nl", "no", "pa", "pl", "pt", "ro", "ru", "sk", "sl", "sq",
    "sr", "sv", "sw", "ta", "te", "th", "tl", "tr", "uk", "ur", "vi", "zh",
]  # fmt: skip

# Soniox serves each region from its own hosts. An API key belongs to a project in one region
# and only works with that region's endpoints.
REGIONS = ("us", "eu", "jp", "in")
DEFAULT_REGION = "us"


def _host(service: str, region: str) -> str:
    """Soniox host of a service: the US has no region label (stt-rt.soniox.com)."""
    if region not in REGIONS:
        raise ValueError(f"Unknown Soniox region {region!r}, expected one of {', '.join(REGIONS)}")
    return f"{service}.soniox.com" if region == DEFAULT_REGION else f"{service}.{region}.soniox.com"


def stt_url(region: str = DEFAULT_REGION) -> str:
    """Real-time speech-to-text WebSocket of a region."""
    return f"wss://{_host('stt-rt', region)}/transcribe-websocket"


def tts_url(region: str = DEFAULT_REGION) -> str:
    """Real-time text-to-speech WebSocket of a region."""
    return f"wss://{_host('tts-rt', region)}/tts-websocket"


def tts_models_url(region: str = DEFAULT_REGION) -> str:
    """Text-to-speech models API of a region."""
    return f"https://{_host('api', region)}/v1/tts-models"


STT_URL = stt_url()
TTS_URL = tts_url()
TTS_MODELS_URL = tts_models_url()

STT_MODEL = "stt-rt-v6"
# Soniox removes a model on a date (https://docs.soniox.com/stt/models); a setting that still
# names it goes to its successor, the same API
REPLACED_STT_MODELS = {"stt-rt-v5": STT_MODEL}


@dataclass
class SttSettings:
    """Soniox real-time speech-to-text settings."""

    model: str = STT_MODEL
    language: str = "ru"
    """Used when the client does not send a supported language."""

    language_hints_strict: bool = True
    context_terms: list[str] = field(default_factory=list)
    context_text: str = ""
    endpoint_latency_adjustment_level: int = 2
    endpoint_sensitivity: float = 0.3
    max_endpoint_delay_ms: int = 1500
    wake_words: list[str] = field(default_factory=list)
    """Wake word phrases to cut from the start of the transcript, with anything before them.

    For satellites that send the buffered audio including the wake word.
    """

    wake_word_window_ms: int = 3000
    """The wake word is only looked for among words starting this early in the audio."""

    max_utterance_s: float = 15.0
    """Safety limit: finalize the utterance if Soniox has not detected its end by then."""

    url: str = STT_URL

    debug_audio_dir: str = ""
    """Save the audio of each session as WAV here (debugging only)."""

    def __post_init__(self) -> None:
        self.model = REPLACED_STT_MODELS.get(self.model, self.model)


@dataclass
class TtsSettings:
    """Soniox real-time text-to-speech settings."""

    enabled: bool = True
    model: str = ""
    """Empty: the first model reported by Soniox."""

    voice: str = ""
    """Used when the client does not request a known voice. Empty: the first voice of the model."""

    language: str = "ru"
    """Language of the synthesized speech: Wyoming clients send a voice name, not a language."""

    speed: float = 1.0
    sample_rate: int = 24000
    url: str = TTS_URL
    models_url: str = TTS_MODELS_URL


@dataclass
class Settings:
    """All server settings."""

    api_key: str
    uri: str = "tcp://0.0.0.0:10300"
    region: str = DEFAULT_REGION
    """Soniox data residency region of the API key; the endpoints are derived from it."""

    stt: SttSettings = field(default_factory=SttSettings)
    tts: TtsSettings = field(default_factory=TtsSettings)
