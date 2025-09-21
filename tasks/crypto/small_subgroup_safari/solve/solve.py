#!/usr/bin/env python3
import json, math

def inv_mod(x, p): return pow(x, -1, p)
INF = (None, None)
def is_inf(P): return P[0] is None

def ec_add(P, Q, p, a):
    if is_inf(P): return Q
    if is_inf(Q): return P
    x1, y1 = P; x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0: return INF
    if P != Q:
        lam = ((y2 - y1) * inv_mod((x2 - x1) % p, p)) % p
    else:
        lam = ((3 * x1 * x1 + a) * inv_mod((2 * y1) % p, p)) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return (x3, y3)

def ec_mul(k, P, p, a):
    if k == 0 or is_inf(P): return INF
    N = INF; Q = P
    while k > 0:
        if k & 1: N = ec_add(N, Q, p, a)
        Q = ec_add(Q, Q, p, a); k >>= 1
    return N

def bsgs_ec(P, Q, n, p, a):
    m = int(math.isqrt(n)) + 1
    table = {}
    R = INF
    for j in range(m):
        table[R] = j
        R = ec_add(R, P, p, a)
    mP = ec_mul(m, P, p, a)
    neg_mP = (mP[0], (-mP[1]) % p) if not is_inf(mP) else INF
    gamma = Q
    for i in range(m+1):
        if gamma in table:
            j = table[gamma]
            return (i*m + j) % n
        gamma = ec_add(gamma, neg_mP, p, a)
    raise ValueError("no log found")

def crt(residues, moduli):
    x = 0; M = 1
    for (ai, mi) in zip(residues, moduli):
        t = ((ai - x) % mi) * pow(M % mi, -1, mi) % mi
        x += M * t; M *= mi
    return x % M, M

with open("../public/instance.json") as f:
    inst = json.load(f)

p = int(inst["curve"]["p"], 16)
a = int(inst["curve"]["a"], 16)
G = (int(inst["G"]["x"], 16), int(inst["G"]["y"], 16))
Y = (int(inst["Y"]["x"], 16), int(inst["Y"]["y"], 16))

residues = []; moduli = []
for rec in inst["subgroups"]:
    n = int(rec["n"])
    P = (int(rec["Px"], 16), int(rec["Py"], 16))
    Q = (int(rec["Qx"], 16), int(rec["Qy"], 16))
    residues.append(bsgs_ec(P, Q, n, p, a))
    moduli.append(n)

d, M = crt(residues, moduli)

assert ec_mul(d, G, p, a) == Y
for rec in inst["subgroups"]:
    n = int(rec["n"])
    P = (int(rec["Px"], 16), int(rec["Py"], 16))
    Q = (int(rec["Qx"], 16), int(rec["Qy"], 16))
    assert ec_mul(d % n, P, p, a) == Q

print("d =", hex(d))
print("OK")
