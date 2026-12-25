<p align="center">
  <img src="https://raw.githubusercontent.com/NarihitoM/pixefied-py/main/assets/logo.png" alt="pixefied" width="100%" />
</p>

# pixefied

Lightweight, zero-dependency Python SDK for **pixefied** — converts images into structured visual analytics, ML classifications, similarity scores, and deterministic scene descriptions built for **non-vision (text-only) AI models**.

## Install

```bash
pip install pixefied
```

## Quick Start

```python
from pixefied import PixefiedClient

client = PixefiedClient()
result = client.analyze("./sample.png")

print(result.description)
print(result.to_prompt(fmt="markdown"))
```

## Supported Inputs (No Local File Needed)

Pass images directly from FastAPI/Flask uploads, URLs, base64, or disk:

```python
client.analyze(await file.read())
client.analyze("https://example.com/photo.jpg")
client.analyze("data:image/png;base64,...")
client.analyze("./sample.png")
```

## Train & Classify Custom Labels

```python
model = client.train([
    ("character_a", "./a1.png"),
    ("character_b", "./b1.png"),
])

prediction = client.analyze("./test.png", preset="custom", custom_model=model)
```

## Compare Two Images

```python
diff = client.compare("./img1.png", "./img2.png")
print(diff.similarity, diff.likely_duplicate)
```

## Output Format

### `analyze()` Response (`result.raw` JSON / typed attributes)

```json
{
  "meta": {
    "width": 640,
    "height": 640,
    "format": "jpeg",
    "aspectRatio": "1:1",
    "imageType": "photo",
    "brightness": "balanced",
    "sharpness": "sharp",
    "dominantColors": [
      { "hex": "#1b3249", "name": "charcoal", "ratio": 0.298 },
      { "hex": "#dadddf", "name": "white", "ratio": 0.282 },
      { "hex": "#7cb3e4", "name": "sky blue", "ratio": 0.26 },
      { "hex": "#4199b1", "name": "teal", "ratio": 0.161 }
    ]
  },
  "labels": [
    { "name": "seashore", "confidence": 0.297, "source": "onnx-general" },
    { "name": "sandbar", "confidence": 0.1786, "source": "onnx-general" },
    { "name": "promontory", "confidence": 0.1383, "source": "onnx-general" }
  ],
  "objects": [
    {
      "name": "person",
      "confidence": 0.9154,
      "region": "bottom-center",
      "box": { "x": 363, "y": 276, "width": 106, "height": 331 }
    },
    {
      "name": "backpack",
      "confidence": 0.3298,
      "region": "center",
      "box": { "x": 388, "y": 337, "width": 63, "height": 96 }
    }
  ],
  "text": {
    "fullText": "",
    "blocks": []
  },
  "description": "A balanced, sharp square photo (640x640, 1:1) classified as seashore (30%), sandbar (18%), promontory (14%). Detected objects: 1 person (bottom-center), 1 backpack (center). Dominant colors: charcoal, white, sky blue.",
  "timingMs": 420
}
```

### `to_prompt()` Formats (for Non-Vision LLMs)

**`markdown` (default):**

```text
[Image Analysis]
- Summary: A balanced, sharp square photo (640x640, 1:1) classified as seashore (30%), sandbar (18%), promontory (14%). Detected objects: 1 person (bottom-center), 1 backpack (center). Dominant colors: charcoal, white, sky blue.
- Type: photo (640x640, balanced, sharp)
- Labels: seashore (30%), sandbar (18%), promontory (14%)
- Objects: person (92%, bottom-center), backpack (33%, center)
- Dominant Colors: charcoal (#1b3249, 30%), white (#dadddf, 28%), sky blue (#7cb3e4, 26%), teal (#4199b1, 16%)
```

**`compact`:**

```text
IMG[photo 640x640 balanced/sharp] | LABELS[seashore (30%), sandbar (18%), promontory (14%)] | OBJECTS[person (92%, bottom-center), backpack (33%, center)] | COLORS[charcoal (#1b3249, 30%), white (#dadddf, 28%), sky blue (#7cb3e4, 26%), teal (#4199b1, 16%)]
```

**`xml`:**

```xml
<image_analysis>
  <summary>A balanced, sharp square photo (640x640, 1:1) classified as seashore (30%), sandbar (18%), promontory (14%). Detected objects: 1 person (bottom-center), 1 backpack (center). Dominant colors: charcoal, white, sky blue.</summary>
  <meta type="photo" width="640" height="640" brightness="balanced" sharpness="sharp" />
  <labels>seashore (30%), sandbar (18%), promontory (14%)</labels>
  <objects>person (92%, bottom-center), backpack (33%, center)</objects>
  <colors>charcoal (#1b3249, 30%), white (#dadddf, 28%), sky blue (#7cb3e4, 26%), teal (#4199b1, 16%)</colors>
</image_analysis>
```

### `compare()` Response

```json
{
  "similarity": 0.9642,
  "color_similarity": 0.9815,
  "structure_similarity": 0.941,
  "likely_duplicate": true
}
```

## Development & Publish

```bash
uv sync
uv run ruff check .
uv run pytest
uv build
uv publish
```
