"""Paths and experiment settings shared by every TicketIQ stage."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

RAW_PATH = ROOT / "data" / "raw" / "all_tickets_processed_improved_v3.csv"
PREPARED_PATH = ROOT / "data" / "processed" / "prepared_table.csv"
MANIFEST_PATH = ROOT / "data" / "week3_manifest.json"
PIPELINE_MANIFEST_PATH = (
    ROOT / "data" / "pipeline_v1" / "tabular" / "pipeline_manifest.json"
)
MODEL_DIR = ROOT / "models"
EVALUATION_DIR = ROOT / "evaluation"

SOURCE_URL = (
    "https://www.kaggle.com/datasets/adisongoh/it-service-ticket-classification-dataset"
)
SOURCE_SHA256 = "044fdace33fa564e1e60453f2941dafc95539c99878b0d32746950394b9dd4d4"

TEXT = "Document"
TARGET = "Topic_group"
COLUMNS = [TEXT, TARGET]
LABELS = [
    "Access",
    "Administrative rights",
    "HR Support",
    "Hardware",
    "Internal Project",
    "Miscellaneous",
    "Purchase",
    "Storage",
]

RANDOM_SEED = 42
TEST_FRACTION = 0.2
NEAR_DUPLICATE_COSINE = 0.9
