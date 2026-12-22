"""Leitor ABC e montador de instruções AVM2 para o playerglobal fixado."""


def parse(g):
    d = g[38:-2]
    i = 4

    def read(n):
        nonlocal i
        i += n
        return d[i - n : i]

    def b():
        return read(1)[0]

    def u():
        a = b()
        return a if a < 128 else (a & 127) + 128 * u()

    def many(fn):
        return [fn() for _ in range(u())]

    def pool(fn):
        return [None] + [fn() for _ in range(u() - 1)]

    def name():
        t = b()
        if t in (7, 13, 9, 14):
            return t, u(), u()
        if t in (15, 16):
            return t, u()
        if t in (17, 18):
            return (t,)
        if t in (27, 28):
            return t, u()
        if t == 29:
            return t, u(), many(u)
        raise Exception(t)

    def method():
        a = i
        n = u()
        r = u()
        args = [u() for _ in range(n)]
        x = u()
        f = b()
        if f & 8:
            many(lambda: (u(), b()))
        if f & 128:
            [u() for _ in range(n)]
        return a, i, x, f, args, r

    def trait():
        start = i
        n = u()
        t = b()
        a = u()
        p = i
        v = u()
        q = i
        if t & 15 in (0, 6):
            if u():
                b()
        if t & 64:
            many(u)
        return n, t, a, v, p, q, start, i

    pool(u)
    pool(u)
    pool(lambda: read(8))
    sp = i
    S = pool(lambda: read(u()).decode())
    se = i
    NS = pool(lambda: (b(), u()))
    pool(lambda: many(u))
    np = i
    N = pool(name)
    mp = i
    M = many(method)
    me = i

    def label(n):
        if not n:
            return "*"
        a = N[n]
        return S[a[2]] if a[0] in (7, 13) else S[a[1]] if a[0] == 9 else "?"

    meta = many(lambda: (u(), many(lambda: (u(), u()))))
    C = []
    for _ in range(u()):
        n = u()
        u()
        if b() & 8:
            u()
        many(u)
        u()
        tc = i
        T = many(trait)
        C.append((n, tc, T, i))
    for _ in C:
        u()
        many(trait)
    many(lambda: (u(), many(trait)))
    bp = i

    def body():
        a = i
        m = u()
        [u() for _ in range(4)]
        code = read(u())
        many(lambda: [u() for _ in range(5)])
        many(trait)
        return m, a, i, code

    B = many(body)
    assert i == len(d)

    def U(n):
        return bytes([n]) if n < 128 else bytes([128 + n % 128]) + U(n >> 7)

    def pack(*args):
        return b"".join(U(v) if type(v) == int else v for v in args)

    def st(s):
        return pack(len(s.encode()), s.encode())

    class Code:
        def __init__(self):
            self.c = b""
            self.labels = {}
            self.jumps = {}

        def put(self, *args):
            self.c += pack(*args)

        def jump(self, op, l):
            self.jumps[len(self.c) + 4] = l
            self.c += bytes([op, 0, 0, 0])

        def label(self, l):
            self.labels[l] = len(self.c)

        def end(self):
            c = bytearray(self.c)
            for x, l in self.jumps.items():
                c[x - 3 : x] = (self.labels[l] - x).to_bytes(3, "little", signed=True)
            return bytes(c)

    def header(n):
        return d[n + len(U(counts[n])) : ends[n]]

    counts = {sp: len(S), np: len(N), mp: len(M), bp: len(B)}
    ends = {sp: se, np: mp, mp: me, bp: len(d)}
    strings = []
    names = []

    def string(s):
        if s in S:
            return S.index(s)
        if s not in strings:
            strings.append(s)
        return len(S) + strings.index(s)

    def q(s, ns=1):
        v = pack(7, ns, string(s))
        if v not in names:
            names.append(v)
        return len(N) + names.index(v)

    return (
        d,
        sp,
        S,
        se,
        NS,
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
    )
