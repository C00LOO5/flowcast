"""Lossless versioned operational JSON storage; hashes remain over logical UTF-8."""

import sqlite3
import zlib


def pack(value):
    raw = value.encode("utf-8")
    compressed = b"FCZ1" + zlib.compress(raw, 6)
    return compressed if len(compressed) < len(raw) else value


def unpack(raw):
    try:
        return (zlib.decompress(raw[4:]) if raw.startswith(b"FCZ1") else raw).decode("utf-8")
    except (zlib.error, UnicodeDecodeError) as exc:
        raise ValueError("Invalid compressed operational evidence") from exc


sqlite3.register_converter("FCJSON", unpack)
