from .common import parse


def assemble(g, chat):
    (
        d,
        sp,
        S,
        se,
        _,
        _,
        _,
        _,
        _,
        _,
        _,
        _,
        B,
        _,
        pack,
        st,
        _,
        header,
        strings,
        _,
        string,
        _,
        _,
    ) = parse(g)
    m, a, b, code = next(t for t in B if t[0] == 4309)
    assert d[a:b] == pack(m, 5, 5, 1, 2, len(code), code, 0, 0)
    new = code
    for i, proto in [(5329, "http://"), (5330, "https://")]:
        assert S[i] == proto + "aqwwiki.wikidot.com/"
        needle = pack(44, i, 70, 8362, 1)
        assert new.count(needle) == 1
        new = new.replace(needle, pack(44, string(proto), 70, 8362, 1))
    assert len(new) == len(code)
    bodynew = pack(m, 5, 5, 1, 2, len(new), new, 0, 0)
    abc = (
        d[:sp]
        + pack(len(S) + len(strings), header(sp), *(st(s) for s in strings))
        + d[se:a]
        + bodynew
        + d[b:]
    )
    return abc
