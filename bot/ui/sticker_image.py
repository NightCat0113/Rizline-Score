"""Sticker art for the collection grid.

Prefers baked PNGs in ``output/stickers`` so production does not need game bundles.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from bot.ui.b40_image import load_bundle_texture


def load_sticker(repo_root: Path, sticker_id: str) -> Image.Image | None:
    baked = _baked_path(repo_root, sticker_id)
    if baked.is_file():
        try:
            with Image.open(baked) as opened:
                return opened.convert("RGBA")
        except OSError:
            pass
    try:
        return load_bundle_texture(repo_root, sticker_id)
    except Exception:
        return None


def bake_stickers(repo_root: Path, sticker_ids: list[str] | None = None) -> tuple[int, int]:
    """Write trimmed ``output/stickers/sticker.NNNNN.N.png``. Returns (ok, failed)."""
    from bot.services.collection import _sticker_ids

    ids = sticker_ids or _sticker_ids(repo_root)
    out_dir = repo_root / "output" / "stickers"
    out_dir.mkdir(parents=True, exist_ok=True)
    ok = 0
    failed = 0
    for sticker_id in ids:
        image = load_bundle_texture(repo_root, sticker_id)
        if image is None:
            failed += 1
            continue
        try:
            trimmed = _trim(image)
            trimmed.save(_baked_path(repo_root, sticker_id), format="PNG", optimize=True)
            ok += 1
        except OSError:
            failed += 1
        finally:
            image.close()
    return ok, failed


def _baked_path(repo_root: Path, sticker_id: str) -> Path:
    name = sticker_id.strip()
    if not name.startswith("sticker."):
        name = f"sticker.{name}"
    return repo_root / "output" / "stickers" / f"{name}.png"


def _trim(image: Image.Image) -> Image.Image:
    current = image.convert("RGBA")
    alpha = current.getchannel("A")
    bbox = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
    if bbox is None:
        return current
    return current.crop(bbox)
