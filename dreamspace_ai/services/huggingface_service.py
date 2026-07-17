"""
services/huggingface_service.py
---------------------------------
Wrapper around the Hugging Face Inference API for text-to-image
generation. Tries the preferred model first and falls back through a
short candidate list if a model is unavailable, loading, or rate
limited, so the app degrades gracefully instead of hard-failing.
"""

import io
import os
import time

import requests
from PIL import Image

FALLBACK_MODELS = [
    os.getenv("HF_BLUEPRINT_MODEL", "black-forest-labs/FLUX.1-dev"),
    "black-forest-labs/FLUX.1-schnell",
    "stabilityai/stable-diffusion-xl-base-1.0",
    "SG161222/RealVisXL_V4.0",
]

API_ROOT = "https://api-inference.huggingface.co/models"


class HuggingFaceServiceError(Exception):
    """Raised for any recoverable HF failure; message is user-friendly."""


def _token() -> str:
    token = os.getenv("HUGGINGFACE_API_TOKEN")
    if not token:
        raise HuggingFaceServiceError(
            "Hugging Face API token is missing. Add HUGGINGFACE_API_TOKEN to your .env file."
        )
    return token


def _request_image(model: str, prompt: str, negative_prompt: str,
                    width: int, height: int, timeout: int = 60) -> bytes:
    headers = {"Authorization": f"Bearer {_token()}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "negative_prompt": negative_prompt,
            "width": width,
            "height": height,
        },
        "options": {"wait_for_model": True},
    }
    resp = requests.post(f"{API_ROOT}/{model}", headers=headers, json=payload, timeout=timeout)

    if resp.status_code == 200 and resp.headers.get("content-type", "").startswith("image"):
        return resp.content

    # Try to surface a readable reason for anything else
    try:
        detail = resp.json()
        error_msg = detail.get("error", str(detail))
    except ValueError:
        error_msg = resp.text[:200]

    raise HuggingFaceServiceError(f"{model} returned {resp.status_code}: {error_msg}")


def generate_image(prompt: str, negative_prompt: str = "", width: int = 1024,
                    height: int = 1024, model: str | None = None,
                    max_retries: int = 2) -> Image.Image:
    """Generate a single image, trying the requested model then falling back."""
    candidates = [model] if model else []
    candidates += [m for m in FALLBACK_MODELS if m not in candidates]

    last_error = None
    for candidate in candidates:
        for attempt in range(max_retries):
            try:
                img_bytes = _request_image(candidate, prompt, negative_prompt, width, height)
                return Image.open(io.BytesIO(img_bytes)).convert("RGB")
            except HuggingFaceServiceError as e:
                last_error = e
                if "503" in str(e) or "loading" in str(e).lower():
                    time.sleep(3)
                    continue
                break  # try next model for non-transient errors
            except requests.exceptions.Timeout:
                last_error = HuggingFaceServiceError(f"{candidate} timed out.")
                break
            except requests.exceptions.ConnectionError:
                raise HuggingFaceServiceError(
                    "Could not connect to Hugging Face. Check your network connection."
                )

    raise HuggingFaceServiceError(
        f"All image models failed. Last error: {last_error}"
    )


def generate_blueprint_image(prompt: str, negative_prompt: str = "") -> Image.Image:
    return generate_image(
        prompt=prompt,
        negative_prompt=negative_prompt or (
            "color, photorealistic, blurry, watermark, text errors, distorted"
        ),
        width=1024,
        height=1024,
        model=os.getenv("HF_BLUEPRINT_MODEL", FALLBACK_MODELS[0]),
    )


def generate_interior_image(prompt: str, negative_prompt: str = "") -> Image.Image:
    return generate_image(
        prompt=prompt,
        negative_prompt=negative_prompt,
        width=1024,
        height=768,
        model=os.getenv("HF_INTERIOR_MODEL", FALLBACK_MODELS[0]),
    )
