"""Export the Power BI star schema (run after scripts/run_evaluation.py).

Usage (from ``Code``)::

    python scripts/export_dashboard.py                      # overwrites dashboard/data (original)
    python scripts/export_dashboard.py --out dashboard/data_planning_fix   # new folder (POST-AUDIT)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import export_powerbi, utils  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=None,
                        help="output folder (default: dashboard/data, which is overwritten)")
    args = parser.parse_args()
    utils.setup_logging()
    out = args.out if args.out is None or args.out.is_absolute() else export_powerbi.config.CODE_DIR / args.out
    print(export_powerbi.export(out))
