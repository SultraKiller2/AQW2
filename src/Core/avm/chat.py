from .common import parse


def assemble(g, chat):
    (
        d,
        sp,
        S,
        se,
        _,
        np,
        N,
        mp,
        _,
        _,
        _,
        _,
        B,
        _,
        pack,
        st,
        Code,
        header,
        strings,
        names,
        string,
        q,
        label,
    ) = parse(g)
    m, a, b, code = next(t for t in B if t[0] == 4329)
    code = code[:-2]
    assert d[a:b] == pack(
        m, 10, 5, 7, 8, len(code) + 2, code, 41, 71, 1, 2, len(code), len(code), 0, 0, 0
    )
    # Only after portrait session registration. All preexisting early exits skip the chat initialization.
    blob = chat
    c = Code()
    p = c.put
    p(98, 2, 102, q("mcInterface"))
    c.jump(18, "done")
    p(93, 19, 74, 19, 0, 99, 5)
    p(44, string("".join(chr(256 + x) for x in blob)), 99, 6, 36, 0, 99, 7)
    c.label("loop")
    p(9)
    p(
        98,
        5,
        98,
        6,
        98,
        7,
        70,
        q("charCodeAt", 28),
        1,
        37,
        256,
        b"\xa1",
        79,
        q("writeByte"),
        1,
        b"\xc2\x07",
        98,
        7,
        37,
        len(blob),
    )
    c.jump(21, "loop")
    p(
        98,
        5,
        36,
        0,
        97,
        q("position"),
        93,
        104,
        74,
        104,
        0,
        99,
        8,
        98,
        8,
        44,
        string("muChatLoader"),
        97,
        q("name"),
        98,
        2,
        98,
        8,
        79,
        q("addChild"),
        1,
        98,
        8,
        98,
        5,
        79,
        q("loadBytes"),
        1,
    )
    c.label("done")
    extra = c.end()
    co = bytearray(code)
    for i in range(2, len(co) - 3):
        if (
            co[i] in (18, 20, 17)
            and i + 4 + int.from_bytes(co[i + 1 : i + 4], "little") == len(co) - 1
        ):
            co[i + 1 : i + 4] = (len(co) - 1 - i - 4 + len(extra)).to_bytes(3, "little")
    co = bytes(co[:-1]) + extra + bytes([71])
    body = pack(
        m, 10, 9, 7, 8, len(co) + 2, co, 41, 71, 1, 2, len(co), len(co), 0, 0, 0
    )
    abc = (
        d[:sp]
        + pack(len(S) + len(strings), header(sp), *(st(s) for s in strings))
        + d[se:np]
        + pack(len(N) + len(names), header(np), *names)
        + d[mp:a]
        + body
        + d[b:]
    )
    return abc
