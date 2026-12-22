"""Suggest a category for one ticket.

    python -m ticketiq.predict --subject "..." --description "..."

Run ``python -m ticketiq.evaluate`` first to train the models.
"""

import argparse

import joblib

from . import config as cfg
from .modelling import MODELS
from .prepare import clean_text

NOTICE = (
    "This is a model-generated suggestion for human review, not a decision. "
    "No ticket has been routed, closed or changed."
)
CHANCE_WARNING = (
    "WARNING: in evaluation this model did no better than always guessing the most "
    "common category. Do not rely on this suggestion."
)


def load_model(name):
    """Load a locally trained model. Never load .joblib files from other people."""
    path = cfg.MODEL_DIR / f"{name}.joblib"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run: python -m ticketiq.evaluate")
    return joblib.load(path)


def predict(bundle, subject, description):
    subject, description = clean_text(subject), clean_text(description)
    if not subject or not description:
        raise ValueError("Subject and description must both contain text.")
    category = str(bundle["model"].predict([f"{subject}\n{description}"])[0])
    return {
        "suggested_category": category,
        "model": bundle["name"],
        "notice": NOTICE,
        "warning": None if bundle["better_than_chance"] else CHANCE_WARNING,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Suggest a support-ticket category.")
    parser.add_argument("--subject", required=True)
    parser.add_argument("--description", required=True)
    parser.add_argument("--model", choices=sorted(MODELS), help="default: show both")
    args = parser.parse_args(argv)

    for name in [args.model] if args.model else MODELS:
        try:
            result = predict(load_model(name), args.subject, args.description)
        except (ValueError, FileNotFoundError) as error:
            parser.error(str(error))
        print(f"{result['model']}: {result['suggested_category']}")
        if result["warning"]:
            print(result["warning"])
    print(NOTICE)


if __name__ == "__main__":
    main()
