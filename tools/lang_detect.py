from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage


def detect_language(text: str) -> dict[str, Any]:
    """Pure function — call from anywhere (sibling tools, tests, the unified moderator).

    Returns: {"lang": "kk" | "ru" | "en" | "mixed", "confidence": float in [0.0, 1.0]}
    """
    if not text or not text.strip():
        return {"lang": "en", "confidence": 0.0}

    # TODO: replace with fastText lid.176 / cld3 / XLM-R based language detector.
    # Steps:
    #   - Run the detector on `text`
    #   - Map detector labels to one of {kk, ru, en}
    #   - If multiple supported languages share comparable probability, return "mixed"
    return {"lang": "ru", "confidence": 0.99}


class LangDetectTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        text = tool_parameters.get("text") or ""
        yield self.create_json_message(detect_language(text))
