import json

from pixefied import PixefiedClient

MOCK_RESPONSE = {
    "meta": {
        "width": 1280,
        "height": 720,
        "format": "png",
        "aspectRatio": "16:9",
        "imageType": "illustration",
        "brightness": "light",
        "sharpness": "sharp",
        "dominantColors": [
            {"hex": "#38bdf8", "name": "sky blue", "ratio": 0.55},
            {"hex": "#f5f5f5", "name": "white", "ratio": 0.45},
        ],
    },
    "labels": [{"name": "anime character", "confidence": 0.92, "source": "custom-hog-knn"}],
    "objects": [],
    "text": {"fullText": "", "blocks": []},
    "description": "A light, sharp landscape illustration (1280x720, 16:9) classified as anime character (92%).",
    "timingMs": 24,
}


def test_analyze_and_prompt_formatting() -> None:
    def fake_transport(
        url: str,
        method: str,
        headers: dict[str, str],
        body: bytes | None,
    ) -> tuple[int, bytes]:
        assert url == "https://pixefied.vercel.app/api/analyze"
        assert method == "POST"
        return 200, json.dumps(MOCK_RESPONSE).encode("utf-8")

    client = PixefiedClient(base_url="https://pixefied.vercel.app", transport=fake_transport)
    result = client.analyze("data:image/png;base64,AAAA")

    assert result.meta.image_type == "illustration"
    assert result.labels[0].name == "anime character"
    assert "[Image Analysis]" in result.to_prompt(fmt="markdown")
    assert "<image_analysis>" in result.to_prompt(fmt="xml")
    assert "IMG[illustration 1280x720" in result.to_prompt(fmt="compact")
