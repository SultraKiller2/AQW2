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
        M,
        me,
        _,
        bp,
        B,
        U,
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
    alias = len(N)
    names.append(pack(9, string("mugetsuOriginalNavigate"), 168))
    c = Code()
    p = c.put
    j = c.jump

    def op(*args):
        p(bytes(args))

    def literal(s):
        p(44, string(s))

    op(0xD0, 48, 0xD1)
    j(18, "normal")
    op(0xD1)
    p(102, 1064, b"\xd7\xd3")
    j(18, "normal")
    for proto in ["http", "https"]:
        op(0xD3)
        p(70, q("toLowerCase", 28), 0)
        literal(proto + "://aqwwiki.wikidot.com/")
        p(70, q("indexOf", 28), 1, 36, 0)
        j(19, "wiki")
    op(0xD3)
    p(70, q("toLowerCase", 28), 0)
    literal("https://account.aq.com/charpage?id=")
    p(70, q("indexOf", 28), 1, 36, 0)
    j(19, "wiki")
    c.label("normal")
    p(93, alias, b"\xd1\xd2", 79, alias, 2, 71)
    c.label("wiki")
    p(96, 134)
    literal("MugetsuWikiLink")
    literal("/")
    p(70, 3878, 2, 99, 4)
    p(98, 4, 102, 514, 93, q("getTimer", 4), 70, q("getTimer", 4), 0)
    literal("|")
    op(0xA0, 0xD3, 0xA0)
    p(97, q("request"))
    p(98, 4, 70, 2194, 0)
    literal("flushed")
    j(20, "normal")
    op(71)
    code = c.end()
    a, b, *_ = M[645]
    method = bytearray(d[a:b])
    assert method[5] == 40
    method[5] = 8
    bodynew = pack(len(M), 5, 5, 1, 2, len(code), code, 0, 0)
    abc = (
        d[:sp]
        + pack(len(S) + len(strings), header(sp), *(st(s) for s in strings))
        + d[se:np]
        + pack(
            len(N) + len(names),
            header(np),
            *names,
            len(M) + 1,
            header(mp),
            bytes(method),
        )
        + d[me:186030]
        + U(509)
        + d[186032:188060]
        + U(len(M))
        + d[188062:189331]
        + pack(alias, 1, 0, 645)
        + d[189331:bp]
        + pack(len(B) + 1, header(bp), bodynew)
    )
    return abc
