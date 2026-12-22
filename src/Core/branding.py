"""Recursos PE e título da janela da versão Windows x64."""

import re
import struct
from pathlib import Path
import pefile

ROOT = Path(__file__).resolve().parent


def brand(b):
    pe = pefile.PE(data=b, fast_load=True)
    pe.parse_data_directories(directories=[2])
    a = bytearray(b)
    icon = (ROOT.parent / "Launcher/app.ico").read_bytes()
    imgs = []
    for entry in range(9):
        length, pos = struct.unpack_from("<II", icon, 14 + 16 * entry)
        imgs.append(icon[pos : pos + length])
    icons, group, ver = [
        [n.directory.entries[0].data.struct for n in e.directory.entries]
        for e in pe.DIRECTORY_ENTRY_RESOURCE.entries
    ]
    g = pe.get_offset_from_rva(group[0].OffsetToData)
    i = 0x1BA3230
    a[i:g] = bytes(g - i)
    for j, (d, png) in enumerate(zip(icons, imgs)):
        t = g + 6 + j * 14
        assert png[19] == b[t]
        struct.pack_into(
            "<II", a, d.get_file_offset(), pe.get_rva_from_offset(i), len(png)
        )
        struct.pack_into("<I", a, t + 8, len(png))
        a[i : i + len(png)] = png
        i = (i + len(png) + 7) & ~7
    assert i <= g
    a[0x15EA178:0x15EE178] = (ROOT.parent.parent / "assets/window.rgba").read_bytes()

    def wide(s):
        return (s + "\0").encode("utf-16le")

    def align(n):
        return (n + 3) & ~3

    def block(i):
        n, l, k = struct.unpack_from("<HHH", b, i)
        j = i + 6
        while b[j : j + 2] != bytes(2):
            j += 2
        key = b[i + 6 : j].decode("utf-16le")
        pos = align(j + 2)
        end = pos + l * (2 if k else 1)
        val = b[pos:end]
        vals = dict(
            CompanyName="AQW2",
            ProductName="AQW2",
            FileDescription="AQW2",
            InternalName="AQW2Core",
            OriginalFilename="AQW2Core.exe",
        )
        if key in vals:
            val = wide(vals[key])
            l = len(val) // 2
        r = bytearray(b[i:pos] + val)
        forchild = align(end)
        while forchild < i + n:
            c, forchild = block(forchild)
            r += bytes(align(len(r)) - len(r)) + c
        struct.pack_into("<HH", r, 0, len(r), l)
        return r, align(i + n)

    v = ver[0]
    j = pe.get_offset_from_rva(v.OffsetToData)
    r, _ = block(j)
    assert len(r) <= v.Size
    a[j : j + v.Size] = r.ljust(v.Size, b"\0")
    struct.pack_into("<I", a, v.get_file_offset() + 4, len(r))
    for m in re.finditer(b"Mugetsu", b):
        j = m.start()
        if j in (
            0x15E2207,
            0x15E2231,
            0x15DC291,
            0x15DF911,
            0x15DE895,
            0x15DAFA1,
            0x15DAFCF,
        ):
            n = b[j - 1]
            end = b.index(b"\0", j) + 1
            a[j - 1 : end] = bytes([n - 3]) + b"AQW2" + b[j + 7 : end] + bytes(3)
        elif j == 0x15DE4B5:
            a[j : j + 12] = b"AQW2Core.exe"
        else:
            a[j : j + 7] = b"AQW2   "
    assert len(a) == len(b)
    return bytes(a)
