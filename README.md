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

## Development & Publish

```bash
uv sync
uv run ruff check .
uv run pytest
uv build
uv publish
```
