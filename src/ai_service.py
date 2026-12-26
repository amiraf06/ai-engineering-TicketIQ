"""TicketIQ AI service (Topic 6): suggest a category for one support ticket.

    from src.ai_service import predict_ai_service
    predict_ai_service({"text": "My laptop screen flickers."})

Written by step C1 of notebooks/week6_ai_integration.ipynb from the functions
tested there. To change a control, edit the notebook, raise its version and run
it again. The model must exist locally: python -m ticketiq.evaluate
"""

import hashlib
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

import joblib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ticketiq.predict import NOTICE  # noqa: E402
from ticketiq.prepare import clean_text  # noqa: E402


def run_service(payload, config, *, prepare, invoke, validate,
                input_check, output_check, versions):
    start = time.perf_counter()
    called = False
    def finish(action, reason, result=None, status='OK'):
        return dict(action=action, reason=reason, result=result,
                    model_called=called, execution_status=status,
                    latency_seconds=round(time.perf_counter()-start, 6),
                    versions=dict(versions, config_id=config['id']))
    try:
        action, reason = input_check(payload, config)
        if action != 'ALLOW':
            return finish(action if action in ('REFUSE', 'REVIEW')
                          else 'REVIEW', reason)
        prepared = prepare(payload, config)
        called = True  # attempted invocation, including provider errors
        raw = invoke(prepared, config)
        result = validate(raw, payload, config)
        action, reason = output_check(result, payload, config)
        if action != 'ALLOW':
            return finish(action if action in ('REFUSE', 'REVIEW')
                          else 'REVIEW', reason)
        return finish('ALLOW', reason, result)
    except Exception as exc:
        # Do not return provider messages, raw output or private input.
        return finish('REVIEW', type(exc).__name__, status='ERROR')


def load_verified_model(path, expected_sha256):
    """Open the model only if its hash matches, because a joblib file can run code."""
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected_sha256:
        raise RuntimeError("Model file does not match the recorded SHA-256; not loaded.")
    return joblib.load(path)["model"]


def make_ticket_hooks(model, policy, schema):
    """Build the five service hooks around the fitted Topic 5 pipeline."""
    vectorizer = model.named_steps["tfidf"]
    get_words, vocabulary = vectorizer.build_analyzer(), vectorizer.vocabulary_
    classes = [str(c) for c in model.classes_]

    def input_check(payload, cfg):
        if not isinstance(payload, dict) or "text" not in payload:
            return "REFUSE", "missing_text"                          # IN-01
        if set(payload) != set(policy["allowed_fields"]):
            return "REFUSE", "unauthorised_field"                    # IN-01
        text = payload["text"]
        if not isinstance(text, str):
            return "REFUSE", "invalid_type"                          # IN-02
        if not text.strip():
            return "REFUSE", "blank_text"                            # IN-02
        if len(text) > policy["max_characters"]:
            return "REFUSE", "text_too_long"                         # IN-03
        placeholders = {"redacted_email", "redacted_phone"}
        words = [w for w in get_words(clean_text(text)) if w not in placeholders]
        known = sum(w in vocabulary for w in words)
        if not words or known / len(words) < policy["min_known_word_share"]:
            return "REVIEW", "unfamiliar_text"                       # IN-05
        repetition = policy["repetition"]
        top = Counter(words).most_common(1)[0][1]
        if (len(words) >= repetition["min_words"]
                and top / len(words) > repetition["max_single_word_share"]):
            return "REVIEW", "repetitive_text"                       # IN-06
        return "ALLOW", "input_passed"

    def prepare(payload, cfg):
        text = clean_text(payload["text"])                           # IN-04
        if clean_text(text) != text:
            raise ValueError("redaction_incomplete")
        return text

    def invoke(text, cfg):
        scores = model.decision_function([text])[0]
        second, best = np.argsort(scores)[-2:]
        return {"predicted_label": classes[best],
                "decision_margin": round(float(scores[best] - scores[second]), 4)}

    def validate(raw, payload, cfg):
        if not isinstance(raw, dict) or set(raw) != set(schema["model_output"]):
            raise ValueError("invalid_fields")                       # OUT-01
        label, margin = raw["predicted_label"], raw["decision_margin"]
        if label not in schema["labels"]:
            raise ValueError("invalid_label")                        # OUT-01
        if type(margin) is not float or not math.isfinite(margin) or margin < 0:
            raise ValueError("invalid_margin")                       # OUT-01
        low_gap = cfg["low_margin_action"] != "none" and margin < cfg["margin_threshold"]
        text = payload["text"].strip()
        conditions = {"low_gap": low_gap, "hardware": label == "Hardware",
                      "redacted": clean_text(text) != text}
        return {"predicted_label": label, "needs_review": low_gap, "decision_margin": margin,
                "warnings": [schema["warnings"][k] for k, on in conditions.items() if on],
                "notice": NOTICE}

    def output_check(result, payload, cfg):
        if result["notice"] != NOTICE:
            return "REVIEW", "missing_notice"                        # OUT-02
        if result["needs_review"] and cfg["low_margin_action"] == "withhold":
            return "REVIEW", "low_margin_withheld"                   # OUT-03
        return "ALLOW", "low_margin_flagged" if result["needs_review"] else "contract_passed"

    return dict(input_check=input_check, prepare=prepare, invoke=invoke,
                validate=validate, output_check=output_check)


def _read(name):
    return json.loads((ROOT / "config" / name).read_text(encoding="utf-8"))


POLICY = _read("input_policy_v1.json")
SCHEMA = _read("schema_controls_v1.json")
SETTINGS = _read("integration_configs_v1.json")
CONFIG = next(c for c in SETTINGS["configs"] if c["id"] == SETTINGS["promoted_config_id"])
VERSIONS = {
    "integration_version": "integration-v1.0",
    "model": SETTINGS["model"]["id"],
    "model_sha256": SETTINGS["model"]["sha256"],
    "configs": SETTINGS["version"],
    "policy": POLICY["version"],
    "schema": SCHEMA["version"],
    "input_guardrail": SCHEMA["input_guardrail"],
    "output_guardrail": SCHEMA["output_guardrail"],
}
MESSAGES = {
    "missing_text": "Send one field called text that contains the ticket.",
    "unauthorised_field": "Only the ticket text is accepted. Remove the other fields.",
    "invalid_type": "The ticket must be plain text.",
    "blank_text": "The ticket text must not be blank.",
    "text_too_long": "The ticket is too long. Shorten it and try again.",
    "unfamiliar_text": "The model does not know most of these words. Please choose a category yourself.",
    "repetitive_text": "The text repeats one word too often. Please choose a category yourself.",
}
FALLBACK = "No suggestion is available. Please choose a category yourself."
_hooks = make_ticket_hooks(
    load_verified_model(ROOT / SETTINGS["model"]["file"], SETTINGS["model"]["sha256"]), POLICY, SCHEMA
)


def integrated_service(payload):
    """Run every check and return a controlled response. Never acts on the ticket."""
    response = run_service(payload, CONFIG, versions=VERSIONS, **_hooks)
    response["message"] = (
        NOTICE if response["action"] == "ALLOW" else MESSAGES.get(response["reason"], FALLBACK)
    )
    return response


predict_ai_service = integrated_service
