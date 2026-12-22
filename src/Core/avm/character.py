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
    m, a, b, code = next(t for t in B if t[0] == 4309)
    assert d[a:b] == pack(m, 5, 5, 1, 2, len(code), code, 0, 0)
    assert code[:17] == bytes.fromhex("d030d112400000d166a808d7d312360000")
    legacy = "https://www.aq.com/aw-character.asp?id="
    target = "https://account.aq.com/CharPage?id="
    c = Code()
    p = c.put
    j = c.jump
    p(code[:3])
    j(18, "normal")
    p(code[7:13])
    j(18, "normal")
    p(211, 44, string(legacy), 70, 8362, 1, 36, 0)
    j(20, "original")
    p(44, string(target), 211, 36, len(legacy), 70, q("substring", 28), 1, b"\xa0\xd7")
    c.label("original")
    p(code[17:71])
    c.label("normal")
    p(code[71:])
    new = c.end()
    assert code[71] == 93 and S[N[8362][2]] == "indexOf"
    bodynew = pack(m, 5, 5, 1, 2, len(new), new, 0, 0)
    abc = (
        d[:sp]
        + pack(len(S) + len(strings), header(sp), *(st(s) for s in strings))
        + d[se:np]
        + pack(len(N) + len(names), header(np), *names)
        + d[mp:a]
        + bodynew
        + d[b:]
    )
    return abc
