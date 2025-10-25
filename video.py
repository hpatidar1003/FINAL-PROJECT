from __future__ import annotations

from pathlib import Path
from typing import List

from PIL import Image

import lsb


def _sorted_pngs(directory: Path) -> List[Path]:
    return sorted([p for p in directory.iterdir() if p.suffix.lower() == ".png"])


def _frame_capacity_bytes(frame_path: Path) -> int:
    img = Image.open(frame_path)
    if img.mode != "RGB":
        img = img.convert("RGB")
    # Capacity per frame minus header overhead (magic + length = 12 bytes)
    return lsb._compute_capacity_bytes(img) - (len(lsb.MAGIC) + 4)


def encode_frames(input_frames_dir: str, output_frames_dir: str, payload: bytes) -> None:
    """Embed payload across a sequence of PNG frames.

    Each frame stores an independent chunk with its own header. Decoding collects
    chunks until a frame without a valid header is encountered.
    """
    in_dir = Path(input_frames_dir)
    out_dir = Path(output_frames_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    frames = _sorted_pngs(in_dir)
    if not frames:
        raise ValueError("No PNG frames found in the input directory")

    remaining = memoryview(payload)
    frame_index = 0
    for frame in frames:
        if not remaining:
            # Copy remaining frames unchanged
            img = Image.open(frame)
            img.save(out_dir / frame.name, format="PNG")
            continue
        cap = _frame_capacity_bytes(frame)
        if cap <= 0:
            # Not enough capacity in this frame; copy as-is
            img = Image.open(frame)
            img.save(out_dir / frame.name, format="PNG")
            continue
        chunk = remaining[:cap].tobytes()
        lsb.encode_image(str(frame), str(out_dir / frame.name), chunk)
        remaining = remaining[cap:]
        frame_index += 1

    if remaining:
        raise ValueError("Insufficient total frames capacity to embed payload")


def decode_frames(input_frames_dir: str) -> bytes:
    """Extract concatenated payload chunks from a sequence of PNG frames.

    Stops when a frame does not contain a valid header.
    """
    in_dir = Path(input_frames_dir)
    frames = _sorted_pngs(in_dir)
    if not frames:
        raise ValueError("No PNG frames found in the input directory")
    parts: List[bytes] = []
    for frame in frames:
        try:
            part = lsb.decode_image(str(frame))
            parts.append(part)
        except Exception:
            # Assume frames beyond this do not contain data
            break
    if not parts:
        raise ValueError("No embedded data found in frames")
    return b"".join(parts)


