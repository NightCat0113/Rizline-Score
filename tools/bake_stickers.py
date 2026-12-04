"""Bake collection stickers into output/stickers for production (no Unity bundles).

Usage (from the repo root):
  python tools/bake_stickers.py
  python tools/bake_stickers.py --only sticker.00001.0 sticker.00002.1
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bot.ui.sticker_image import bake_stickers


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only",
        nargs="+",
        metavar="STICKER_ID",
        help="Bake only these sticker ids (default: every catalog sticker)",
    )
    args = parser.parse_args()
    ok, failed = bake_stickers(ROOT, args.only)
    print(f"Baked {ok} sticker(s) → output/stickers/ ({failed} failed)")
    if ok == 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
