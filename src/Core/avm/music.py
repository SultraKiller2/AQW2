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
    names.append(pack(9, string("playMapAudioNative"), 168))
    assert S[N[1316][1]] == "play" and N[2098][2] == 168
    c = Code()
    p = c.put
    j = c.jump

    def op(*a):
        p(bytes(a))

    def literal(s):
        p(44, string(s))

    op(0xD0, 0x30, 0xD2, 0x24, 0)
    j(0x16, "play")
    qual = q("getQualifiedClassName", 4)
    p(93, qual, b"\xd0", 70, qual, 1, 70, q("toLowerCase", 28), 0, 99, 4)
    for token in ["music", "bgm", "song"]:
        p(98, 4)
        literal(token)
        p(70, q("indexOf", 28), 1, 36, 0)
        j(24, "prefs")
    j(16, "play")
    c.label("prefs")
    p(96, 134)
    literal("AQLite_Data")
    literal("/")
    p(70, 3878, 2, 102, 514, 102, q("dOptions"), 99, 5)
    p(98, 5)
    j(18, "play")
    p(98, 5, 102, q("bMuteMusic"))
    j(17, "mute")
    p(98, 5, 102, q("iSoundMusic"), 36, 0)
    j(26, "play")
    c.label("mute")
    p(93, 52, 36, 0, 74, 52, 1, b"\xd7")
    c.label("play")
    op(0xD0, 0xD1, 0xD2, 0xD3)
    p(70, alias, 3, 72)
    code = c.end()
    method = bytearray(d[142036:142050])
    assert method[6] == 40
    method[6] = 8
    bodynew = pack(len(M), 5, 6, 5, 6, len(code), code, 0, 0)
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
        + d[me:166657]
        + pack(15)
        + d[166658:166710]
        + U(len(M))
        + d[166712:166742]
        + pack(alias, 1, 0, 3370)
        + d[166742:bp]
        + pack(len(B) + 1, header(bp), bodynew)
    )
    return abc
