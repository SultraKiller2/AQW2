from .common import parse


def assemble(g, chat):
    c = p = j = None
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
        C,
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
    _, tc, T, end = next(x for x in C if label(x[0]) == "TextField")

    def label(i):
        return S[N[i][2]] if N[i][0] in (7, 13) else S[N[i][1]] if N[i][0] == 9 else "?"

    k, t, _, setID, *_ = next(t for t in T if label(t[0]) == "text" and t[1] & 15 == 3)
    m, a, b, code = next(t for t in B if t[0] == setID)
    assert code[:2] == bytes.fromhex("d030") and d[a:b] == pack(
        setID, 12, 2, 7, 8, len(code), code, 0, 0
    )
    enter = q("muBadgePortrait")
    leave = q("muBadgeRemoved")

    def loc(n):
        p(98, n)

    def save(n):
        p(99, n)

    def val(x):
        p(44, string(x))

    def get(x):
        p(102, q(x))

    def put(x):
        p(97, q(x))

    def start():
        nonlocal c, p, j
        c = Code()
        p = c.put
        j = c.jump
        p(b"\xd0\x30")

    def so():
        p(96, 134)
        val("MugetsuHud")
        val("/")
        p(70, 3878, 2)
        save(4)

    def send():
        loc(4)
        get("data")
        loc(3)
        put("state")
        loc(4)
        p(79, 2194, 0)

    def finish(idx):
        c.label("end")
        p(71)
        code = c.end()
        return pack(
            idx,
            10,
            5,
            7,
            8,
            len(code) + 2,
            code,
            41,
            71,
            1,
            2,
            len(code),
            len(code),
            0,
            0,
            0,
        )

    start()
    loc(0)
    get("name")
    val("strName")
    j(20, "pass")
    loc(1)
    j(18, "pass")
    loc(0)
    p(79, enter, 0)
    c.label("pass")
    hook = c.end() + code[2:]
    setter = pack(setID, 12, 2, 7, 8, len(hook), hook, 0, 0)
    start()
    loc(0)
    get("parent")
    save(1)
    loc(1)
    j(18, "end")
    loc(1)
    get("name")
    val("mcPortrait")
    j(20, "end")
    loc(1)
    get("parent")
    save(2)
    loc(2)
    j(18, "end")
    loc(2)
    get("name")
    val("ui")
    j(20, "end")
    loc(2)
    get("muBadgeSession")
    j(17, "end")
    loc(2)
    get("stage")
    j(18, "end")
    so()
    val("on:")
    p(93, 8363, 70, 8363, 0, b"\xa0")
    save(3)
    loc(2)
    val("removedFromStage")
    loc(0)
    p(102, leave, 79, q("addEventListener"), 2)
    loc(2)
    loc(3)
    put("muBadgeSession")
    send()
    up = finish(len(M))
    start()
    loc(1)
    get("currentTarget")
    save(2)
    loc(2)
    val("removedFromStage")
    loc(0)
    p(102, leave, 79, q("removeEventListener"), 2)
    loc(2)
    get("muBadgeSession")
    save(3)
    loc(2)
    p(32)
    put("muBadgeSession")
    so()
    loc(4)
    get("data")
    get("state")
    loc(3)
    j(20, "end")
    val("off")
    save(3)
    send()
    down = finish(len(M) + 1)
    abc = (
        d[:sp]
        + pack(len(S) + len(strings), header(sp), *(st(x) for x in strings))
        + d[se:np]
        + pack(
            len(N) + len(names),
            header(np),
            *names,
            len(M) + 2,
            header(mp),
            0,
            1,
            1,
            0,
            1,
            1,
            0,
            1,
            0,
        )
        + d[me:tc]
        + pack(len(T) + 2)
        + d[tc + len(U(len(T))) : end]
        + pack(enter, 1, 0, len(M), leave, 1, 0, len(M) + 1)
        + d[end:bp]
        + pack(len(B) + 2)
        + d[bp + len(U(len(B))) : a]
        + setter
        + d[b:]
        + up
        + down
    )
    return abc
