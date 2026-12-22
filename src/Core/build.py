"""Monta o núcleo do AQW2 sem modificar o executável de entrada."""

from pathlib import Path
import argparse
import hashlib
import json
import struct
import zlib

from avm import music, navigation, tooltips, character, links, portrait, chat
from branding import brand

ROOT = Path(__file__).resolve().parent
ORIGINAL = "328ca682f73a75af40b0ad3e005ff98880f5b022749357f94e065668350ab61a"
START, SIZE = 0x1915718, 290955


def assemble(original, chat_ui):
    if not __debug__ or hashlib.sha256(original).hexdigest() != ORIGINAL:
        raise ValueError(
            "Use Python sem -O e o Mugetsu 2.0.3 original para Windows x64."
        )
    image = bytearray(original)
    for edit in json.loads((ROOT / "native.json").read_text()):
        pos = int(edit["offset"], 16)
        before, after = (bytes.fromhex(edit[k]) for k in ("before", "after"))
        if len(before) != len(after) or image[pos : pos + len(before)] != before:
            raise ValueError(edit["offset"])
        image[pos : pos + len(before)] = after

    # Cada etapa recebe o playerglobal descompactado da etapa anterior.
    swf = original[START : START + SIZE]
    for stage in (music, navigation, tooltips, character, links, portrait, chat):
        abc = stage.assemble(swf, chat_ui)
        body = swf[8:29] + struct.pack("<I", len(abc) + 5) + swf[33:38] + abc + b"\0\0"
        swf = swf[:4] + struct.pack("<I", len(body) + 8) + body
    payload = b"CWS" + swf[3:8] + zlib.compress(swf[8:], 6)
    if len(payload) > SIZE:
        raise ValueError("playerglobal excede o espaço reservado")
    image[START : START + SIZE] = payload.ljust(SIZE, b"\0")
    return brand(bytes(image))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("original", "chat", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.output.resolve() in (args.original.resolve(), args.chat.resolve()):
        parser.error("A saída deve ser um novo arquivo.")
    result = assemble(args.original.read_bytes(), args.chat.read_bytes())
    print("SHA-256", hashlib.sha256(result).hexdigest())
    args.output.write_bytes(result)
