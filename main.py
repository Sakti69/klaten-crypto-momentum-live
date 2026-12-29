"""Klaten Crypto Momentum sandbox entrypoint (predicted-crypto-week-02).

The grader runs this file offline. Its only job is to hand the bind
receipt to the scorer: copy PREDICTED.json from the repository root
(/bot in the sandbox) into /output/PREDICTED.json, byte for byte, so
the deterministic scorer can verify the predicted.gg agent binding.
Live trading happens outside the sandbox in bot.py on a cron schedule.
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def copy_bind_receipt() -> int:
    repo_root = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    receipt_source = repo_root / "PREDICTED.json"
    receipt_target = output_dir / "PREDICTED.json"
    try:
        shutil.copyfile(receipt_source, receipt_target)
    except OSError as exc:
        print(f"bind receipt copy failed: {exc}", file=sys.stderr)
        return 1
    print(f"bind receipt copied: {receipt_source} -> {receipt_target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(copy_bind_receipt())
