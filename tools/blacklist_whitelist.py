from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage


def check_lists(
    text: str,
    blacklist: str = "",
    whitelist: str = "",
    fuzzy: bool = False,
    fuzzy_threshold: float = 0.85,
) -> dict[str, Any]:
    """Pure function — call from anywhere.

    `blacklist` / `whitelist` are comma-separated strings.

    Returns: {
        "flagged": bool,
        "matched_words": list[str],
        "list_type": "blacklist" | "whitelist" | None
    }
    """
    if not text or not text.strip():
        return {"flagged": False, "matched_words": [], "list_type": None}

    _ = [w.strip().lower() for w in blacklist.split(",") if w.strip()]
    _ = [w.strip().lower() for w in whitelist.split(",") if w.strip()]
    _ = (fuzzy, fuzzy_threshold)

    # TODO: replace with real matcher.
    # Suggested implementation:
    #   - Tokenise `text` (lowercase, strip punctuation, optional stemming for ru/kk)
    #   - Exact: substring / whole-word match against each list
    #   - Fuzzy (when `fuzzy=True`): rapidfuzz.fuzz.partial_ratio >= fuzzy_threshold*100
    #   - Lists may also be loaded from plugin storage via `self.session.storage`
    #   - Whitelist matches override blacklist hits when configured
    return {"flagged": False, "matched_words": [], "list_type": None}


class BlacklistWhitelistTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        text = tool_parameters.get("text") or ""
        blacklist = tool_parameters.get("blacklist") or ""
        whitelist = tool_parameters.get("whitelist") or ""
        fuzzy = bool(tool_parameters.get("fuzzy", False))
        fuzzy_threshold = float(tool_parameters.get("fuzzy_threshold", 0.85))
        yield self.create_json_message(
            check_lists(text, blacklist, whitelist, fuzzy, fuzzy_threshold)
        )
