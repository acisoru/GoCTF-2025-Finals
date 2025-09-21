def invmod(a, m):
    t, newt = 0, 1
    r, newr = m, a % m
    while newr:
        q = r // newr
        t, newt = newt, t - q * newt
        r, newr = newr, r - q * newr
    if r != 1:
        return None
    return t % m

def strip_poly(p, mod):
    while len(p) > 1 and p[-1] % mod == 0:
        p.pop()
    return [c % mod for c in p]

def psub(p, q, mod):
    n = max(len(p), len(q))
    r = [0] * n
    for i in range(n):
        r[i] = ((p[i] if i < len(p) else 0) - (q[i] if i < len(q) else 0)) % mod
    return strip_poly(r, mod)

def pdivmod(p, q, mod):
    p = strip_poly(p[:], mod)
    q = strip_poly(q[:], mod)
    inv_lead = invmod(q[-1] % mod, mod)
    if inv_lead is None:
        return None, None
    out = [0] * max(1, (len(p) - len(q) + 1))
    while len(p) >= len(q) and not (len(p) == 1 and p[0] == 0):
        coef = (p[-1] * inv_lead) % mod
        deg = len(p) - len(q)
        out[deg] = coef
        sub = [0] * deg + [(coef * c) % mod for c in q]
        p = psub(p, sub, mod)
        if len(p) < len(q):
            break
    return strip_poly(out, mod), strip_poly(p, mod)

def pgcd(a, b, mod):
    a = strip_poly(a[:], mod)
    b = strip_poly(b[:], mod)
    while not (len(b) == 1 and b[0] % mod == 0):
        q, r = pdivmod(a, b, mod)
        if q is None:
            break
        a, b = b, r
    lead = a[-1] % mod
    inv = invmod(lead, mod)
    if inv is not None:
        a = [(c * inv) % mod for c in a]
    return strip_poly(a, mod)

def unhex(h):
    h = h.replace("0x", "").replace("\\", "").replace("\n", "").replace(" ", "")
    return int(h, 16)

# ------------------ challenge.txt -----------------
e  = 3

N  = unhex("""0x
9d9499f29e8b88236194656f9261a4e4d46d765268075c712053a4f780666cfb
0b8394486aa998dc8d0cd3bd1cd96af0102fa0db3458ce7438efaf708be8109a
ee15bec4a2d7c0200cbfef1dc71bc3083eb96209a14ac3bbafd10534638c90f5
69725a594f3cb9374e022c6d2b63f96a36a320a037d95b432cd4764d2ee93b59
""")

a  = unhex("""0x
27c58abec79ba119cfa125c30ce2fa0e3a5ad5013ae6ce48d99b795f424ebaa5
c55924dd48875e0719d026ee35f184a1b040a7c9ba6e5cfb7726c1c5ee9d7a03
6d5ebcb1b3b05cc1666a25c517840e8fd8eacfae629f118664ec5000e5bef809
bf5cf78a3ef9dc35c986a5e90360d2ab25c8041e681884260e8cd40a182510bf
""")

b  = unhex("""0x
067119343b9eee22c3224107e8fa6c87c12cf706fb8c4fd57097b7448b18e4a0
15cbb04cf34d85dd7490782df7d514b416d2d9576dc2d9f9735f1ecd6f18db45
bf5a76f844a99c62ad0c9738e818d921a25da43896e4e02ead80e8ada182cbe4
64ff1725feeed6702d4b00defe62be17bad830af437e2c5409f7b29c904d5384
""")

c1 = unhex("""0x
40fcc2c45813612d1e8a35928ab4c128582055612a0cdd25985e8a16a9b6db04
e14bb189168b7dcaad84d3c9621bc10a7095ff97739bb7d77728de9d16345c70
f6589b418419618104281687c55b680e78415303a1dac9a4e11713e1e110044a
fd82e983b81d93cb53169c12388cb0ea14e9e8e3b4d0e5d398f1844054ec66fa
""")

c2 = unhex("""0x
058875d95b9ffc20712ec514ab25a4ac9c135ca3449635a75ada45557b03319a
fbd6ca2cc89670da0cd1f669ddfd29ebd61284722aab8ff24f1764a3d61906cb
a43114e55321f94dd4dd87081660ce0e7f59091a0448e76349c134fb3152f028
a537bcab6a240a9e86cb157d36484b38b34f556ba62af1ca53a865
""")
# --------------------------------------------------

u = a % N
v = b % N
f1 = [(v*v*v - c1) % N, (3*u*v*v) % N, (3*u*u*v) % N, (u*u*u) % N]
f2 = [(-c2) % N, 0, 0, 1]

g = pgcd(f1, f2, N)
if len(g) != 2 or (g[-1] % N) != 1:
    raise RuntimeError("Unexpected gcd degree; check inputs")

m = (-g[0]) % N

m_bytes = m.to_bytes((m.bit_length() + 7) // 8, 'big')
try:
    print(m_bytes.decode())
except UnicodeDecodeError:
    print(m_bytes)
