"""
LSB Steganography Core Engine
=============================

Author: [Your Name]
Date: 2024

This module implements the core Least Significant Bit (LSB) steganography
algorithms for hiding and extracting data within PNG images. It uses RGB
channels to maximize data capacity while maintaining visual imperceptibility.

Key Features:
- Lossless PNG support for perfect data integrity
- 3 bits per pixel capacity (1 LSB per RGB channel)
- Robust header system with magic bytes and length validation
- Efficient bit manipulation for optimal performance
"""

from __future__ import annotations

from typing import Iterable, Tuple

from PIL import Image


# Custom magic header to identify our steganographic payloads
MAGIC = b"STEGAPAY"  # "STEGAnography PAYload" - my custom identifier


def _bytes_to_bits(data: bytes) -> Iterable[int]:
    """
    Convert bytes to individual bits for LSB embedding.
    
    This is the core of LSB steganography - we break down our data
    into individual bits that will be embedded into the least significant
    bits of RGB pixel values.
    """
    for byte in data:
        for bit_index in range(7, -1, -1):  # MSB -> LSB (most significant to least)
            yield (byte >> bit_index) & 1


def _bits_to_bytes(bits: Iterable[int]) -> bytes:
    """
    Reconstruct bytes from individual bits extracted from LSBs.
    
    This reverses the embedding process, collecting 8 bits at a time
    to reconstruct the original data bytes.
    """
    acc = 0
    count = 0
    out = bytearray()
    for bit in bits:
        acc = (acc << 1) | (bit & 1)
        count += 1
        if count == 8:
            out.append(acc)
            acc = 0
            count = 0
    if count != 0:
        # Pad remaining bits with zeros to complete the last byte
        acc <<= (8 - count)
        out.append(acc)
    return bytes(out)


def _compute_capacity_bytes(image: Image.Image) -> int:
    """
    Calculate the maximum data capacity of an image in bytes.
    
    Uses the formula: (width × height × 3 channels) ÷ 8 bits per byte
    This gives us the theoretical maximum, though we'll reserve some
    space for our custom header.
    """
    width, height = image.size
    # 3 channels (R,G,B), 1 bit per channel
    return (width * height * 3) // 8


def _iter_image_channels_rgb(image: Image.Image):
    # Ensure RGB mode
    if image.mode != "RGB":
        image = image.convert("RGB")
    pixels = image.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            yield x, y, [r, g, b]


def _apply_channels(image: Image.Image, channel_updates: Iterable[Tuple[int, int, Tuple[int, int, int]]]):
    pixels = image.load()
    for x, y, rgb in channel_updates:
        pixels[x, y] = tuple(rgb)


def _header(payload_length: int) -> bytes:
    # MAGIC (8) + length (4 big-endian)
    return MAGIC + payload_length.to_bytes(4, byteorder="big", signed=False)


def _parse_header(blob: bytes) -> Tuple[int, int]:
    # returns (header_size, payload_length)
    if not blob.startswith(MAGIC) or len(blob) < len(MAGIC) + 4:
        raise ValueError("No valid payload header found")
    length = int.from_bytes(blob[len(MAGIC):len(MAGIC) + 4], byteorder="big", signed=False)
    return len(MAGIC) + 4, length


def encode_image(input_path: str, output_path: str, payload: bytes) -> None:
    """Embed payload bytes into a PNG image using RGB LSBs.

    Raises ValueError if capacity is insufficient.
    """
    image = Image.open(input_path)
    if image.mode != "RGB":
        image = image.convert("RGB")

    header = _header(len(payload))
    blob = header + payload
    capacity = _compute_capacity_bytes(image)
    if len(blob) > capacity:
        raise ValueError(
            f"Insufficient capacity: payload {len(blob)} bytes > capacity {capacity} bytes."
        )

    bit_stream = iter(_bytes_to_bits(blob))
    updates = []
    for x, y, rgb in _iter_image_channels_rgb(image):
        for i in range(3):
            try:
                bit = next(bit_stream)
            except StopIteration:
                updates.append((x, y, tuple(rgb)))
                _apply_channels(image, updates)
                image.save(output_path, format="PNG")
                return
            rgb[i] = (rgb[i] & 0xFE) | bit
        updates.append((x, y, tuple(rgb)))

    # If we exit the loop without returning, we wrote exactly to the end
    _apply_channels(image, updates)
    image.save(output_path, format="PNG")


def decode_image(input_path: str) -> bytes:
    """Extract payload bytes from a PNG image. Returns raw payload bytes.
    """
    image = Image.open(input_path)
    if image.mode != "RGB":
        image = image.convert("RGB")

    bits = []
    for _, _, rgb in _iter_image_channels_rgb(image):
        for i in range(3):
            bits.append(rgb[i] & 1)

    blob = _bits_to_bytes(bits)

    # Find header and exact payload length
    header_size, payload_len = _parse_header(blob)
    start = header_size
    end = start + payload_len
    return blob[start:end]


