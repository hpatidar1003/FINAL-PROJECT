from __future__ import annotations

import argparse
import sys
from pathlib import Path

from lsb import encode_image, decode_image
from video import encode_frames, decode_frames
import crypto as crypto_utils


def _read_payload_from_args(args: argparse.Namespace) -> bytes:
    if args.text is not None and args.file is not None:
        raise SystemExit("Use either --text or --file, not both")
    if args.text is None and args.file is None:
        raise SystemExit("Provide --text or --file")
    if args.text is not None:
        return args.text.encode("utf-8")
    file_path = Path(args.file)
    if not file_path.exists():
        raise SystemExit(f"File not found: {file_path}")
    return file_path.read_bytes()


def _maybe_encrypt(data: bytes, password: str | None) -> bytes:
    if password:
        return crypto_utils.encrypt_with_password(data, password)
    return data


def _maybe_decrypt(data: bytes, password: str | None) -> bytes:
    if crypto_utils.is_encrypted(data):
        if not password:
            raise SystemExit("Payload is encrypted. Provide --password to decrypt.")
        return crypto_utils.decrypt_with_password(data, password)
    return data


def cmd_encode(args: argparse.Namespace) -> None:
    payload = _read_payload_from_args(args)
    payload = _maybe_encrypt(payload, args.password)
    encode_image(args.in_image, args.out_image, payload)
    print(f"Written: {args.out_image}")


def cmd_decode(args: argparse.Namespace) -> None:
    data = decode_image(args.in_image)
    data = _maybe_decrypt(data, args.password)
    if args.out is None and args.expect_text:
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            raise SystemExit("Decoded data is not valid UTF-8. Specify --out to save bytes.")
        print(text)
        return
    if args.out is None:
        # Default to stdout if UTF-8
        try:
            sys.stdout.write(data.decode("utf-8"))
            return
        except UnicodeDecodeError:
            raise SystemExit("Binary data detected. Use --out to save to a file.")
    Path(args.out).write_bytes(data)
    print(f"Saved: {args.out}")


def cmd_video_encode(args: argparse.Namespace) -> None:
    payload = _read_payload_from_args(args)
    payload = _maybe_encrypt(payload, args.password)
    encode_frames(args.in_dir, args.out_dir, payload)
    print(f"Written frames to: {args.out_dir}")


def cmd_video_decode(args: argparse.Namespace) -> None:
    data = decode_frames(args.in_dir)
    data = _maybe_decrypt(data, args.password)
    if args.out is None and args.expect_text:
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            raise SystemExit("Decoded data is not valid UTF-8. Specify --out to save bytes.")
        print(text)
        return
    if args.out is None:
        try:
            sys.stdout.write(data.decode("utf-8"))
            return
        except UnicodeDecodeError:
            raise SystemExit("Binary data detected. Use --out to save to a file.")
    Path(args.out).write_bytes(data)
    print(f"Saved: {args.out}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="LSB steganography for PNG images")
    sub = p.add_subparsers(dest="command", required=True)

    pe = sub.add_parser("encode", help="Embed text or file in an image")
    pe.add_argument("--in", dest="in_image", required=True, help="Input PNG image path")
    pe.add_argument("--out", dest="out_image", required=True, help="Output PNG image path")
    g = pe.add_mutually_exclusive_group(required=True)
    g.add_argument("--text", help="Text to hide")
    g.add_argument("--file", help="File to hide")
    pe.add_argument("--password", help="Password for encryption (optional)")
    pe.set_defaults(func=cmd_encode)

    pd = sub.add_parser("decode", help="Extract hidden payload from an image")
    pd.add_argument("--in", dest="in_image", required=True, help="Stego PNG image path")
    pd.add_argument("--out", help="Path to save extracted data (optional)")
    pd.add_argument("--password", help="Password to decrypt (if encrypted)")
    pd.add_argument("--expect-text", action="store_true", help="Fail if decoded data is not UTF-8 text")
    pd.set_defaults(func=cmd_decode)

    # Video commands (frame sequences)
    pvenc = sub.add_parser("video-encode", help="Embed payload across PNG frames in a folder")
    pvenc.add_argument("--in-dir", required=True, help="Directory with source PNG frames (sorted by name)")
    pvenc.add_argument("--out-dir", required=True, help="Directory to write stego PNG frames")
    g2 = pvenc.add_mutually_exclusive_group(required=True)
    g2.add_argument("--text", help="Text to hide")
    g2.add_argument("--file", help="File to hide")
    pvenc.add_argument("--password", help="Password for encryption (optional)")
    pvenc.set_defaults(func=cmd_video_encode)

    pvdec = sub.add_parser("video-decode", help="Extract payload from PNG frames in a folder")
    pvdec.add_argument("--in-dir", required=True, help="Directory with stego PNG frames")
    pvdec.add_argument("--out", help="Path to save extracted data (optional)")
    pvdec.add_argument("--password", help="Password to decrypt (if encrypted)")
    pvdec.add_argument("--expect-text", action="store_true", help="Fail if decoded data is not UTF-8 text")
    pvdec.set_defaults(func=cmd_video_decode)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


