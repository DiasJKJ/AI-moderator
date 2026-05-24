from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage


def detect_pii(text: str, redact: bool = True) -> dict[str, Any]:
    """Pure function — call from anywhere.

    Returns: {
        "has_pii": bool,
        "entities": [{"type": "PERSON" | "ORG" | "LOC" | "PHONE" | "IIN",
                      "text": str, "start": int, "end": int}],
        "redacted_text": str
    }
    """
    if not text or not text.strip():
        return {"has_pii": False, "entities": [], "redacted_text": text or ""}

    # TODO: replace with real NER pipeline.
    # Suggested implementation:
    #   - spaCy / HuggingFace transformer for PERSON / ORG / LOC
    #   - Regex for PHONE (e.g. +7XXXXXXXXXX) and IIN (12-digit Kazakhstani ID)
    #   - Merge spans, sort by `start`, build redacted text by replacing each span
    #     with f"[{entity_type}]" when `redact` is True.
    entities: list[dict[str, Any]] = []
    has_pii = False
    redacted_text = text

    return {"has_pii": has_pii, "entities": entities, "redacted_text": redacted_text}


class PiiNerTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        text = tool_parameters.get("text") or ""
        redact = bool(tool_parameters.get("redact", True))
        yield self.create_json_message(detect_pii(text, redact))
