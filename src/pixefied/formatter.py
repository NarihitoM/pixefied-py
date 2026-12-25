from __future__ import annotations

import json

from .schemas import AnalysisResult, PromptFormat


def format_prompt(
    result: AnalysisResult,
    fmt: PromptFormat = "markdown",
    include_colors: bool = True,
    include_text: bool = True,
    max_text_length: int = 600,
) -> str:
    if fmt == "json":
        return json.dumps(result.raw, indent=2)

    clean_text = result.text.full_text.strip()[:max_text_length]
    colors = ", ".join(
        f"{c.name} ({c.hex}, {round(c.ratio * 100)}%)" for c in result.meta.dominant_colors
    )
    labels = ", ".join(f"{l.name} ({round(l.confidence * 100)}%)" for l in result.labels)
    objects = ", ".join(
        f"{o.name} ({round(o.confidence * 100)}%, {o.region})" for o in result.objects
    )

    if fmt == "compact":
        segments = [
            (
                f"IMG[{result.meta.image_type} {result.meta.width}x{result.meta.height} "
                f"{result.meta.brightness}/{result.meta.sharpness}]"
            ),
            f"LABELS[{labels}]" if labels else "",
            f"OBJECTS[{objects}]" if objects else "",
            f"COLORS[{colors}]" if include_colors and colors else "",
            f"TEXT[{' '.join(clean_text.split())}]" if include_text and clean_text else "",
        ]
        return " | ".join(s for s in segments if s)

    if fmt == "xml":
        lines = [
            "<image_analysis>",
            f"  <summary>{result.description}</summary>",
            (
                f'  <meta type="{result.meta.image_type}" width="{result.meta.width}" '
                f'height="{result.meta.height}" brightness="{result.meta.brightness}" '
                f'sharpness="{result.meta.sharpness}" />'
            ),
        ]
        if labels:
            lines.append(f"  <labels>{labels}</labels>")
        if objects:
            lines.append(f"  <objects>{objects}</objects>")
        if include_colors and colors:
            lines.append(f"  <colors>{colors}</colors>")
        if include_text and clean_text:
            lines.append(f"  <text>{clean_text}</text>")
        lines.append("</image_analysis>")
        return "\n".join(lines)

    lines = [
        "[Image Analysis]",
        f"- Summary: {result.description}",
        (
            f"- Type: {result.meta.image_type} ({result.meta.width}x{result.meta.height}, "
            f"{result.meta.brightness}, {result.meta.sharpness})"
        ),
    ]
    if labels:
        lines.append(f"- Labels: {labels}")
    if objects:
        lines.append(f"- Objects: {objects}")
    if include_colors and colors:
        lines.append(f"- Dominant Colors: {colors}")
    if include_text and clean_text:
        indented = "\n  ".join(clean_text.splitlines())
        lines.append(f"- Extracted Text:\n  {indented}")
    return "\n".join(lines)
