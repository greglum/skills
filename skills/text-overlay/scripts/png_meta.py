"""Pure-stdlib PNG tEXt metadata chunk embedding and CRC-verified extraction."""

from __future__ import annotations

import json
import struct
import zlib

PAYLOAD_TEXT_CHUNK_KEYWORD = "text-overlay:payload"
_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def embed_payload(png_bytes: bytes, payload: dict) -> bytes:
    """Embed compact ASCII payload JSON into a PNG tEXt chunk after IHDR."""
    if png_bytes[:8] != _PNG_SIGNATURE or len(png_bytes) < 24:
        raise ValueError("input bytes are not a valid PNG image")
    serialized = json.dumps(payload, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
    body = PAYLOAD_TEXT_CHUNK_KEYWORD.encode("latin-1") + b"\x00" + serialized.encode("latin-1")
    chunk = struct.pack(">I", len(body)) + b"tEXt" + body + struct.pack(">I", zlib.crc32(b"tEXt" + body) & 0xFFFFFFFF)
    ihdr_end = 16 + struct.unpack(">I", png_bytes[8:12])[0] + 4
    if ihdr_end > len(png_bytes):
        raise ValueError("malformed PNG IHDR chunk")
    return png_bytes[:ihdr_end] + chunk + png_bytes[ihdr_end:]


def extract_payload(png_bytes: bytes) -> dict | None:
    """Read and CRC-verify embedded payload JSON from a PNG tEXt chunk."""
    if png_bytes[:8] != _PNG_SIGNATURE:
        raise ValueError("input bytes are not a valid PNG image")
    offset = 8
    while offset + 12 <= len(png_bytes):
        length = struct.unpack(">I", png_bytes[offset:offset + 4])[0]
        ctype = png_bytes[offset + 4:offset + 8]
        start, end, crc_end = offset + 8, offset + 8 + length, offset + 12 + length
        if crc_end > len(png_bytes):
            raise ValueError("truncated PNG chunk")
        body = png_bytes[start:end]
        if (zlib.crc32(ctype + body) & 0xFFFFFFFF) != struct.unpack(">I", png_bytes[end:crc_end])[0]:
            raise ValueError(f"CRC mismatch on PNG chunk {ctype!r}")
        if ctype == b"tEXt" and b"\x00" in body:
            kw, val = body.split(b"\x00", 1)
            if kw.decode("latin-1") == PAYLOAD_TEXT_CHUNK_KEYWORD:
                return json.loads(val.decode("ascii"))
        if ctype == b"IEND":
            break
        offset = crc_end
    return None
