from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.blacklist_whitelist import check_lists
from tools.lang_detect import detect_language
from tools.pii_ner import detect_pii
from tools.toxicity import classify_toxicity


class ModerateTool(Tool):
    """One-call moderation pipeline.

    Each sub-check is independently toggleable. Output shape:
        {
            "lang_detect":         {...} | None,
            "pii_ner":             {...} | None,
            "toxicity":            {...} | None,
            "blacklist_whitelist": {...} | None,
            "blocked": bool,         # convenience flag - True if any check failed
            "reasons": list[str]     # human-readable reasons for `blocked=True`
        }

    `blocked` is True when:
      - toxicity reports `is_toxic=True`, or
      - blacklist_whitelist reports `flagged=True`.
    PII detection populates `redacted_text` but does not by itself block - the
    Workflow downstream of this tool decides whether to substitute the redacted
    text or to block on `has_pii`.
    """

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        text = tool_parameters.get("text") or ""

        enable_lang = bool(tool_parameters.get("enable_lang_detect", True))
        enable_pii = bool(tool_parameters.get("enable_pii_ner", True))
        enable_tox = bool(tool_parameters.get("enable_toxicity", True))
        enable_bw = bool(tool_parameters.get("enable_blacklist", False))

        redact_pii = bool(tool_parameters.get("redact_pii", True))
        tox_threshold = float(tool_parameters.get("toxicity_threshold", 0.5))
        blacklist = tool_parameters.get("blacklist") or ""
        whitelist = tool_parameters.get("whitelist") or ""
        fuzzy = bool(tool_parameters.get("fuzzy", False))
        fuzzy_threshold = float(tool_parameters.get("fuzzy_threshold", 0.85))

        lang_result = detect_language(text) if enable_lang else None
        pii_result = detect_pii(text, redact=redact_pii) if enable_pii else None
        tox_result = classify_toxicity(text, threshold=tox_threshold) if enable_tox else None
        bw_result = (
            check_lists(text, blacklist, whitelist, fuzzy, fuzzy_threshold)
            if enable_bw
            else None
        )

        reasons: list[str] = []
        if tox_result and tox_result.get("is_toxic"):
            reasons.append(f"toxicity: {tox_result.get('label', 'toxic')} (score={tox_result.get('score')})")
        if bw_result and bw_result.get("flagged"):
            matched = ", ".join(bw_result.get("matched_words", []))
            reasons.append(f"blacklist: matched [{matched}]")

        result = {
            "lang_detect": lang_result,
            "pii_ner": pii_result,
            "toxicity": tox_result,
            "blacklist_whitelist": bw_result,
            "blocked": bool(reasons),
            "reasons": reasons,
        }

        yield self.create_json_message(result)
