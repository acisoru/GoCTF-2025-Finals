#!/usr/bin/env python3
import json, hashlib, math, random, sys

def mt19937_stream(seed:int, nbytes:int)->bytes:
    r = random.Random(seed)
    out = bytearray()
    while len(out) < nbytes:
        out += r.getrandbits(32).to_bytes(4, 'little')
    return bytes(out[:nbytes])

def xor_bytes(a:bytes, b:bytes)->bytes:
    return bytes(x ^ y for x, y in zip(a, b))

with open("../public/pubkey.json","r") as f: pub = json.load(f)
e = int(pub["e"]); n = int(pub["n_dec"])

with open("../public/msg.txt","rb") as f: msg = f.read()
m = int.from_bytes(hashlib.sha256(msg).digest(), "big")

with open("../public/sig_faulty.txt","r") as f: s_faulty = int(f.read().strip(), 16)
with open("../public/seed_cipher.txt","r") as f: c_seed = int(f.read().strip(), 16)
with open("../public/flag.enc.hex","r") as f: ct = bytes.fromhex(f.read().strip())

t = pow(s_faulty, e, n)
g = math.gcd((t - m) % n, n)
assert 1 < g < n, "Bellcore GCD didn't produce a nontrivial factor"
p, q = g, n // g

ok_q = pow(s_faulty, e, q) == m % q
ok_p = pow(s_faulty, e, p) == m % p
assert ok_q ^ ok_p, "Fault should pass on exactly one prime"
bad_prime = p if not ok_p else q

phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)

seed = pow(c_seed, d, n)
assert 0 <= seed < (1<<32), "Expected 32-bit seed"

ks = mt19937_stream(seed, len(ct))
flag = xor_bytes(ct, ks)
print(flag.decode("utf-8"))