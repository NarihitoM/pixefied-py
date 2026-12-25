from __future__ import annotations

import base64
import json
from collections.abc import Callable
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from .schemas import (
    AnalysisMeta,
    AnalysisResult,
    AnalysisTask,
    BoundingBox,
    ColorSwatch,
    CompareResult,
    CustomModelData,
    DetectedObject,
    HealthResult,
    LabelPrediction,
    ModelPreset,
    OcrBlock,
    OcrResult,
    PromptFormat,
)

ImageInput = str | Path | bytes
TransportFn = Callable[[str, str, dict[str, str], bytes | None], tuple[int, bytes]]

DEFAULT_BASE_URL = "https://pixefied-server.vercel.app"


def _default_transport(
    url: str,
    method: str,
    headers: dict[str, str],
    body: bytes | None,
) -> tuple[int, bytes]:
    req = Request(url=url, data=body, headers=headers, method=method)
    try:
        with urlopen(req, timeout=30) as resp:
            return int(resp.status), resp.read()
    except HTTPError as err:
        return int(err.code), err.read()


def _serialize_image(image: ImageInput) -> str:
    if isinstance(image, bytes):
        encoded = base64.b64encode(image).decode("ascii")
        return f"data:application/octet-stream;base64,{encoded}"
    if isinstance(image, str):
        if image.startswith(("http://", "https://", "data:")):
            return image
        raw = Path(image).read_bytes()
        encoded = base64.b64encode(raw).decode("ascii")
        return f"data:application/octet-stream;base64,{encoded}"
    raw = image.read_bytes()
    encoded = base64.b64encode(raw).decode("ascii")
    return f"data:application/octet-stream;base64,{encoded}"


def _as_float(val: object, default: float = 0.0) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    return default


def _as_int(val: object, default: int = 0) -> int:
    if isinstance(val, int):
        return val
    if isinstance(val, float):
        return int(val)
    return default


def _parse_analysis_result(data: dict[str, object]) -> AnalysisResult:
    raw_meta = data.get("meta")
    meta_dict = raw_meta if isinstance(raw_meta, dict) else {}

    colors: list[ColorSwatch] = []
    raw_colors = meta_dict.get("dominantColors")
    if isinstance(raw_colors, list):
        for item in raw_colors:
            if isinstance(item, dict):
                colors.append(
                    ColorSwatch(
                        hex=str(item.get("hex", "#000000")),
                        name=str(item.get("name", "unknown")),
                        ratio=_as_float(item.get("ratio")),
                    )
                )

    meta = AnalysisMeta(
        width=_as_int(meta_dict.get("width")),
        height=_as_int(meta_dict.get("height")),
        format=str(meta_dict.get("format", "unknown")),
        aspect_ratio=str(meta_dict.get("aspectRatio", "1:1")),
        image_type=str(meta_dict.get("imageType", "photo")),
        brightness=str(meta_dict.get("brightness", "balanced")),
        sharpness=str(meta_dict.get("sharpness", "soft")),
        dominant_colors=colors,
    )

    labels: list[LabelPrediction] = []
    raw_labels = data.get("labels")
    if isinstance(raw_labels, list):
        for item in raw_labels:
            if isinstance(item, dict):
                labels.append(
                    LabelPrediction(
                        name=str(item.get("name", "")),
                        confidence=_as_float(item.get("confidence")),
                        source=str(item.get("source", "")),
                    )
                )

    objects: list[DetectedObject] = []
    raw_objects = data.get("objects")
    if isinstance(raw_objects, list):
        for item in raw_objects:
            if isinstance(item, dict):
                raw_box = item.get("box")
                box_dict = raw_box if isinstance(raw_box, dict) else {}
                objects.append(
                    DetectedObject(
                        name=str(item.get("name", "")),
                        confidence=_as_float(item.get("confidence")),
                        region=str(item.get("region", "")),
                        box=BoundingBox(
                            x=_as_float(box_dict.get("x")),
                            y=_as_float(box_dict.get("y")),
                            width=_as_float(box_dict.get("width")),
                            height=_as_float(box_dict.get("height")),
                        ),
                    )
                )

    raw_text = data.get("text")
    text_dict = raw_text if isinstance(raw_text, dict) else {}
    blocks: list[OcrBlock] = []
    raw_blocks = text_dict.get("blocks")
    if isinstance(raw_blocks, list):
        for item in raw_blocks:
            if isinstance(item, dict):
                blocks.append(
                    OcrBlock(
                        text=str(item.get("text", "")),
                        confidence=_as_float(item.get("confidence")),
                        region=str(item.get("region", "")),
                    )
                )

    ocr = OcrResult(full_text=str(text_dict.get("fullText", "")), blocks=blocks)

    return AnalysisResult(
        meta=meta,
        labels=labels,
        objects=objects,
        text=ocr,
        description=str(data.get("description", "")),
        timing_ms=_as_float(data.get("timingMs")),
        prompt=str(data.get("prompt", "")),
        raw=data,
    )


class PixefiedClient:
    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        api_key: str | None = None,
        preset: ModelPreset = "general",
        tasks: list[AnalysisTask] | None = None,
        top_k: int = 5,
        min_confidence: float = 0.25,
        custom_model: CustomModelData | None = None,
        transport: TransportFn | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._preset = preset
        self._tasks: list[AnalysisTask] = (
            tasks if tasks is not None else ["analytics", "classify", "detect"]
        )
        self._top_k = top_k
        self._min_confidence = min_confidence
        self._custom_model = custom_model
        self._transport = transport or _default_transport

    def set_custom_model(self, model: CustomModelData) -> None:
        self._custom_model = model

    def health(self) -> HealthResult:
        data = self._request("/api/health", "GET")
        raw_endpoints = data.get("endpoints")
        endpoints = [str(e) for e in raw_endpoints] if isinstance(raw_endpoints, list) else []
        return HealthResult(
            service=str(data.get("service", "pixefied")),
            status=str(data.get("status", "unknown")),
            runtime=str(data.get("runtime", "")),
            endpoints=endpoints,
        )

    def analyze(
        self,
        image: ImageInput,
        preset: ModelPreset | None = None,
        tasks: list[AnalysisTask] | None = None,
        top_k: int | None = None,
        min_confidence: float | None = None,
        custom_model: CustomModelData | None = None,
        prompt_format: PromptFormat = "markdown",
    ) -> AnalysisResult:
        active_model = custom_model or self._custom_model
        payload: dict[str, object] = {
            "image": _serialize_image(image),
            "preset": preset or self._preset,
            "tasks": tasks if tasks is not None else self._tasks,
            "topK": top_k if top_k is not None else self._top_k,
            "minConfidence": min_confidence if min_confidence is not None else self._min_confidence,
            "promptFormat": prompt_format,
        }
        if active_model is not None:
            payload["customModel"] = active_model.to_dict()

        data = self._request("/api/analyze", "POST", payload)
        return _parse_analysis_result(data)

    def compare(self, image_a: ImageInput, image_b: ImageInput) -> CompareResult:
        payload: dict[str, object] = {
            "imageA": _serialize_image(image_a),
            "imageB": _serialize_image(image_b),
        }
        data = self._request("/api/compare", "POST", payload)
        return CompareResult(
            similarity=_as_float(data.get("similarity")),
            color_similarity=_as_float(data.get("colorSimilarity")),
            structure_similarity=_as_float(data.get("structureSimilarity")),
            likely_duplicate=bool(data.get("likelyDuplicate", False)),
        )

    def train(self, samples: list[tuple[str, ImageInput]], k: int = 3) -> CustomModelData:
        serialized = [{"label": label, "image": _serialize_image(img)} for label, img in samples]
        data = self._request("/api/train", "POST", {"samples": serialized, "k": k})
        raw_model = data.get("model")
        if not isinstance(raw_model, dict):
            raise TypeError("Invalid model response from pixefied server")
        model = CustomModelData.from_dict(raw_model)
        self._custom_model = model
        return model

    def _request(
        self,
        path: str,
        method: str,
        payload: dict[str, object] | None = None,
    ) -> dict[str, object]:
        headers = {"Content-Type": "application/json"}
        if self._api_key:
            headers["X-API-Key"] = self._api_key

        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        status, raw = self._transport(f"{self._base_url}{path}", method, headers, body)
        if status < 200 or status >= 300:
            raise RuntimeError(f"Pixefied API error ({status}): {raw.decode('utf-8', 'replace')}")

        parsed = json.loads(raw.decode("utf-8"))
        if not isinstance(parsed, dict):
            raise TypeError("Unexpected non-object JSON response from pixefied API")
        return parsed
