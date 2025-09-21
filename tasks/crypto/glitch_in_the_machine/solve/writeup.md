# Writeup — Glitch in the Machine (Crypto)

## TL;DR
- Факторизуем `n` с помощью **Bellcore‑атаки** на «битую» CRT‑подпись.
- Восстанавливаем приватный ключ `d`.
- Расшифровываем маленькое целое `seed`.
- Генерируем поток **MT19937** (32‑битные слова → little‑endian байты) и XOR с `flag.enc.hex`.
- Получаем флаг: `GOCTF{...}`.

---

## Дано
- `pubkey.json`: модуль `n`, экспонента `e = 65537`. Комментарий о форматах: все целые — **большой порядок байт** при кодировании; поток MT19937 — little‑endian **по 32‑битным словам**.
- `msg.txt`: исходное сообщение (хэшируется `SHA‑256` перед подписью).
- `sig_faulty.txt`: «битая» подпись `s'` — **hex**‑целое без padding.
- `seed_cipher.txt`: зашифрованное малое целое `c = seed^e mod n` — **hex**‑целое.
- `flag.enc.hex`: шифртекст флага — **hex**‑байты.

## Почему Bellcore тут работает
Обычная CRT‑сборка подписи:
- `s_p = m^{d mod (p−1)} mod p`
- `s_q = m^{d mod (q−1)} mod q`
- Комбинация через Гарнера: `s = s_q + q * (q^{-1} * (s_p − s_q) mod p)`

Если во время вычислений случился сбой **только в ветке mod p**, получится `s'_p ≠ s_p`, а ветка `mod q` останется корректной. Тогда
- `s'^e ≡ m (mod q)` (верифицируется на `q`),
- но `s'^e ≢ m (mod p)`.

Следовательно, `s'^e − m` делится на `q`, но **не** на `p`. Значит:
```
g = gcd(s'^e − m, n) = q   (или p — в зависимости от того, какая ветка «битая»)
```
Мы мгновенно получаем нетривиальный делитель `n`.

### Практика (важные мелочи)
- Берём хэш: `m = int.from_bytes(SHA256(msg), 'big')`. Именно **хэш**, не `msg` напрямую.
- Считаем `t = pow(s', e, n)` и далее `diff = (t − m) mod n`, затем `g = gcd(diff, n)`.
  Модуль по `n` нужен, чтобы избежать проблем со знаком (`t − m` может быть отрицательным как целое).
- Проверка корректности после факторизации:
  - Убедиться, что `1 < g < n`.
  - Пусть `p = g`, `q = n // g` (или наоборот) — **порядок не важен**.
  - Проверить: `pow(s', e, q) == m % q` и `pow(s', e, p) != m % p`.

## Восстановление ключа и расшифровка seed
- `φ = (p−1)(q−1)`, `d = e^{-1} mod φ`.
- `seed = c^d mod n` — это **малое** целое; по условию генерации оно 32‑битное, т.е. `0 ≤ seed < 2^32`.

## Полный эксплоит (solve.py)
Скрипт делает все шаги и включает проверки.

```python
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
```


## Результат
Запуск `python3 solve/solve.py` выводит:

```
GOCTF{CRT_glitch_leaks_a_prime_then_MT19937_stream_is_not_crypto}
```