"""Week 3 data preparation entry point.

The logic lives in src/ticketiq/prepare.py so that only one pipeline exists. The
earlier version of this script kept duplicates and conflicting labels, which
contradicted the selected Approach B. It remains available in Git history.

    python notebooks/week3_data_preparation.py [--check]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ticketiq.prepare import main  # noqa: E402

if __name__ == "__main__":
    main()
