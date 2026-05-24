from collections.abc import Generator
from typing import Any
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

_model = None
_tokenizer = None

def _load_model():
    global _model, _tokenizer
    if _model is None:
        from transformers import AutoTokenizer, AutoModelForSequenceClassification
        import torch
        model_name = "textdetox/glot500-toxicity-classifier"
        _tokenizer = AutoTokenizer.from_pretrained(model_name)
        _model = AutoModelForSequenceClassification.from_pretrained(model_name)
        _model.eval()
    return _tokenizer, _model


def classify_toxicity(text: str, threshold: float = 0.5) -> dict[str, Any]:
    """Pure function — call from anywhere.
    Returns: {
        "is_toxic": bool,
        "score": float in [0.0, 1.0],
        "label": "non-toxic" | "toxic"
    }
    """
    if not text or not text.strip():
        return {"is_toxic": False, "score": 0.0, "label": "non-toxic"}

    import torch
    import torch.nn.functional as F

    tokenizer, model = _load_model()

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=512,
        padding=True,
    )

    with torch.no_grad():
        logits = model(**inputs).logits

    probs = F.softmax(logits, dim=-1).squeeze()

    # glot500-toxicity-classifier: label 0 = non-toxic, label 1 = toxic
    id2label = model.config.id2label

    toxic_idx = None
    for idx, lbl in id2label.items():
        if "toxic" in lbl.lower() and "non" not in lbl.lower():
            toxic_idx = idx
            break

    if toxic_idx is None:
        # fallback: last index
        toxic_idx = len(id2label) - 1

    score = float(probs[toxic_idx].item())
    is_toxic = score >= threshold
    label = "toxic" if is_toxic else "non-toxic"

    return {"is_toxic": is_toxic, "score": round(score, 4), "label": label}


class ToxicityTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        text = tool_parameters.get("text") or ""
        threshold = float(tool_parameters.get("threshold", 0.5))
        yield self.create_json_message(classify_toxicity(text, threshold))