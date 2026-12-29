import base64
import math
import os
import threading
import time
from pathlib import Path
from typing import Tuple
from urllib.parse import urlparse

from anthropic import AnthropicBedrock
from dotenv import dotenv_values
from openai import AzureOpenAI, DefaultHttpxClient, OpenAI


_settings = dotenv_values(Path(__file__).resolve().parents[1] / "api_keys.env", encoding="utf-8-sig", interpolate=False)
for _name, _value in _settings.items():
    if _value:
        os.environ.setdefault(_name, _value)


def gemini_api_key():
    return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")


_gemini_lock = threading.Lock()
_next_gemini_request = 0.0


def gemini_interval():
    seconds = float(os.getenv("GEMINI_REQUEST_INTERVAL_SECONDS", "10"))
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError("GEMINI_REQUEST_INTERVAL_SECONDS must be finite and nonnegative")
    return seconds


def _pace_gemini_request(request):
    """Space request starts across all Gemini clients and threads in this process."""
    global _next_gemini_request
    with _gemini_lock:
        remaining = _next_gemini_request - time.monotonic()
        if remaining > 0:
            time.sleep(remaining)
        _next_gemini_request = time.monotonic() + gemini_interval()


def parse_model_spec(model_spec: str) -> Tuple[str, str]:
    """Split provider|model strings into components; default to Azure when unspecified."""
    provider = "azure"
    model_name = model_spec
    if model_spec and "|" in model_spec:
        provider_part, model_part = model_spec.split("|", 1)
        provider = provider_part.strip().lower()
        model_name = model_part.strip()
    else:
        model_name = model_spec.strip()
    return provider, model_name


def create_client(provider: str, model: str):
    """Instantiate an LLM client for the specified provider/model."""
    # Numeric seconds work with both httpx and httpx2 SDK clients.
    timeout = float(os.getenv("DEACTION_TIMEOUT_SECONDS", "60"))
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("DEACTION_TIMEOUT_SECONDS must be a positive finite number")

    if provider == "azure":
        return AzureOpenAI(
            api_key=os.getenv("AZURE_API_KEY"),
            api_version=os.getenv("AZURE_API_VERSION"),
            azure_endpoint=os.getenv("AZURE_ENDPOINT"),
            timeout=timeout,
        )

    if provider == "together":
        return OpenAI(
            api_key=os.getenv("TOGETHER_API_KEY"),
            base_url="https://api.together.ai/v1",
            timeout=timeout,
        )

    if provider in ("openai", "gemini"):
        if provider == "gemini":
            key = gemini_api_key()
            if not key:
                raise ValueError("Set GEMINI_API_KEY in api_keys.env or your environment.")
            base_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
        else:
            key = os.getenv("OPENAI_API_KEY")
            base_url = os.getenv("OPENAI_BASE_URL")
        client_kwargs = {"api_key": key, "timeout": timeout}
        if base_url:
            client_kwargs["base_url"] = base_url
            if urlparse(base_url).hostname == "generativelanguage.googleapis.com" and gemini_interval():
                client_kwargs["http_client"] = DefaultHttpxClient(
                    event_hooks={"request": [_pace_gemini_request]}
                )
        if os.getenv("DEACTION_SINGLE_ATTEMPT") == "1":
            client_kwargs["max_retries"] = 0
        return OpenAI(**client_kwargs)

    if provider == "local":
        base_url = os.getenv("LOCAL_OPENAI_BASE_URL", "http://localhost:8000/v1")
        return OpenAI(
            base_url=base_url,
            api_key="EMPTY",
            timeout=timeout,
        )

    if provider == "aws":
        if "claude" not in model.lower():
            raise ValueError(f"AWS provider only supports Claude models, got: {model}")
        return AnthropicBedrock(
            aws_region=os.getenv("AWS_REGION"),
            aws_access_key=os.getenv("AWS_ACCESS_KEY"),
            aws_secret_key=os.getenv("AWS_SECRET_KEY"),
        )

    raise ValueError(f"Unsupported provider: {provider}")


def encode_image(image_content: bytes) -> str:
    return base64.b64encode(image_content).decode("utf-8")


COORDINATE_ACTION_LABELS = {
    "click": "click",
    "doubleClick": "double-click",
    "rightClick": "right-click",
    "middleClick": "middle-click",
    "moveTo": "move cursor",
    "moveRel": "move cursor (relative)",
    "dragTo": "drag",
    "dragRel": "drag (relative)",
    "mouseDown": "mouse down",
    "mouseUp": "mouse up",
}

ANNOTATION_COLORS = [
    (239, 71, 111),   # pink/red
    (63, 193, 201),   # teal
    (255, 196, 0),    # amber
    (87, 117, 144),   # slate
    (27, 153, 139),   # green
    (244, 162, 97),   # orange
]
