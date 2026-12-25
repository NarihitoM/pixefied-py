from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

ImageType = Literal["photo", "screenshot", "document", "illustration", "graphic"]
BrightnessLevel = Literal["dark", "balanced", "light"]
SharpnessLevel = Literal["blurry", "soft", "sharp"]
AnalysisTask = Literal["analytics", "classify", "detect", "ocr"]
ModelPreset = Literal["general", "anime", "custom"]
PromptFormat = Literal["markdown", "xml", "compact", "json"]


@dataclass(frozen=True)
class ColorSwatch:
    hex: str
    name: str
    ratio: float


@dataclass(frozen=True)
class AnalysisMeta:
    width: int
    height: int
    format: str
    aspect_ratio: str
    image_type: str
    brightness: str
    sharpness: str
    dominant_colors: list[ColorSwatch]


@dataclass(frozen=True)
class LabelPrediction:
    name: str
    confidence: float
    source: str


@dataclass(frozen=True)
class BoundingBox:
    x: float
    y: float
    width: float
    height: float


@dataclass(frozen=True)
class DetectedObject:
    name: str
    confidence: float
    region: str
    box: BoundingBox


@dataclass(frozen=True)
class OcrBlock:
    text: str
    confidence: float
    region: str


@dataclass(frozen=True)
class OcrResult:
    full_text: str
    blocks: list[OcrBlock]


@dataclass(frozen=True)
class CompareResult:
    similarity: float
    color_similarity: float
    structure_similarity: float
    likely_duplicate: bool


@dataclass(frozen=True)
class HealthResult:
    service: str
    status: str
    runtime: str
    endpoints: list[str]


@dataclass(frozen=True)
class CustomSampleVector:
    label: str
    vector: list[float]


@dataclass(frozen=True)
class CustomModelData:
    version: int
    algorithm: str
    k: int
    samples: list[CustomSampleVector]
    centroids: dict[str, list[float]]

    def to_dict(self) -> dict[str, object]:
        return {
            "version": self.version,
            "algorithm": self.algorithm,
            "k": self.k,
            "samples": [{"label": s.label, "vector": s.vector} for s in self.samples],
            "centroids": self.centroids,
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> CustomModelData:
        raw_samples = data.get("samples", [])
        samples: list[CustomSampleVector] = []
        if isinstance(raw_samples, list):
            for item in raw_samples:
                if isinstance(item, dict):
                    label = str(item.get("label", ""))
                    raw_vec = item.get("vector", [])
                    vec = [float(v) for v in raw_vec] if isinstance(raw_vec, list) else []
                    samples.append(CustomSampleVector(label=label, vector=vec))

        raw_centroids = data.get("centroids", {})
        centroids: dict[str, list[float]] = {}
        if isinstance(raw_centroids, dict):
            for key, val in raw_centroids.items():
                if isinstance(val, list):
                    centroids[str(key)] = [float(v) for v in val]

        return cls(
            version=int(data.get("version", 1)) if isinstance(data.get("version"), int) else 1,
            algorithm=str(data.get("algorithm", "hog-color-knn")),
            k=int(data.get("k", 3)) if isinstance(data.get("k"), int) else 3,
            samples=samples,
            centroids=centroids,
        )


@dataclass
class AnalysisResult:
    meta: AnalysisMeta
    labels: list[LabelPrediction]
    objects: list[DetectedObject]
    text: OcrResult
    description: str
    timing_ms: float
    prompt: str = ""
    raw: dict[str, object] = field(default_factory=dict)

    def to_prompt(
        self,
        fmt: PromptFormat = "markdown",
        include_colors: bool = True,
        include_text: bool = True,
        max_text_length: int = 600,
    ) -> str:
        from .formatter import format_prompt

        return format_prompt(
            self,
            fmt=fmt,
            include_colors=include_colors,
            include_text=include_text,
            max_text_length=max_text_length,
        )
