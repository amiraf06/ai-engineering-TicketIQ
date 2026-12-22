"""Paths and experiment settings shared by every TicketIQ stage."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

RAW_PATH = ROOT / "data" / "raw" / "customer_support_tickets.csv"
PREPARED_PATH = ROOT / "data" / "processed" / "prepared_table.csv"
MANIFEST_PATH = ROOT / "data" / "week3_manifest.json"
PIPELINE_MANIFEST_PATH = (
    ROOT / "data" / "pipeline_v1" / "tabular" / "pipeline_manifest.json"
)
MODEL_DIR = ROOT / "models"
EVALUATION_DIR = ROOT / "evaluation"

SOURCE_URL = "https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset"
SOURCE_SHA256 = "b06a9cde84da65db388bd964d75f88ee1eed96607cf75d0c35f09c3f11bf8bea"

SUBJECT = "Ticket Subject"
DESCRIPTION = "Ticket Description"
TARGET = "Ticket Type"
COLUMNS = [SUBJECT, DESCRIPTION, TARGET]
LABELS = [
    "Billing inquiry",
    "Cancellation request",
    "Product inquiry",
    "Refund request",
    "Technical issue",
]

RANDOM_SEED = 42
TEST_FRACTION = 0.2
NEAR_DUPLICATE_COSINE = 0.9
