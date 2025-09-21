#!/usr/bin/env python3
from scapy.all import rdpcap, UDP, Raw
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from decimal import Decimal, getcontext
import re, sys

getcontext().prec = 30  # точная дробь секунды

def parse_dnp3_min(raw: bytes):
    # Transport(1) + AppCtrl(1) + Func(1) + IIN1(1) + IIN2(1) + rest
    if len(raw) < 5: return (False, 0, 0, b"")
    is_resp = (raw[2] == 0x81)
    return (is_resp, raw[3], raw[4], raw[5:])

def frac_ms_us(ts_float):
    # дробная часть секунды -> (ms, us) целыми, без плавающих погрешностей
    ts = Decimal(str(ts_float))
    sec = int(ts)  # целые секунды
    frac = ts - Decimal(sec)
    us = int((frac * Decimal(1_000_000)).to_integral_value(rounding='ROUND_HALF_UP'))
    if us >= 1_000_000:
        us -= 1_000_000
        sec += 1
    ms = us // 1000
    return sec, ms, us

def bits_to_bytes(bits, msb_first=True):
    L = len(bits) - (len(bits) % 8)
    out = bytearray()
    for i in range(0, L, 8):
        b = 0
        if msb_first:
            for j in range(8): b = (b << 1) | bits[i+j]
        else:
            for j in range(8): b |= (bits[i+j] << j)
        out.append(b)
    return bytes(out)

def main(pcap_path):
    pkts = rdpcap(pcap_path)

    # Собираем ответы от outstation: UDP sport==20000
    by_sec = {}
    all_dnp3 = []
    for p in pkts:
        if not p.haslayer(UDP) or not p.haslayer(Raw): 
            continue
        udp = p[UDP]
        if udp.sport != 20000 and udp.dport != 20000:
            continue
        raw = bytes(p[Raw].load)
        is_resp, i1, i2, rest = parse_dnp3_min(raw)
        sec, ms, us = frac_ms_us(p.time)
        all_dnp3.append((sec, ms, us, is_resp, i2, rest))
        if is_resp and udp.sport == 20000:
            by_sec.setdefault(sec, []).append((ms, us, (i2 & 0x40) != 0))

    if not by_sec:
        raise SystemExit("[-] Нет DNP3 ответов (sport 20000).")

    # Берем битовую секунду — с макс числом ответов
    sec_slot = max(by_sec, key=lambda s: len(by_sec[s]))
    records = by_sec[sec_slot]
    print(f"[i] sec_slot={sec_slot}, responses_in_slot={len(records)}")
    if len(records) < 512:
        print("[!] Внимание: меньше 512 ответов в слоте — возможно лишний шум.")

    # Сортировка по ms DESC, затем us DESC (тай-брейкер)
    records.sort(key=lambda t: (-t[0], -t[1]))

    bits = [1 if b else 0 for (ms, us, b) in records]
    # обрезаем до 512
    bits = bits[:512]

    # Перебор MSB/LSB и порядка DESC/ASC для страховки
    candidate_hex = None
    tried_orders = []
    for desc in (True, False):
        seq = bits if desc else list(reversed(bits))
        for msb_first in (True, False):
            msg = bits_to_bytes(seq, msb_first=msb_first)
            try:
                s = msg.decode('ascii').strip()
            except UnicodeDecodeError:
                s = ''
            m = re.fullmatch(r'[0-9a-fA-F]{64}', s)
            tried_orders.append((desc, msb_first, s[:16]))
            if m:
                candidate_hex = m.group(0).lower()
                best = (desc, msb_first)
                break
        if candidate_hex:
            break

    if not candidate_hex:
        print("[!] Пробы порядка/ориентации:", tried_orders[:3], "...")

    print(f"[i] Order: {'DESC' if best[0] else 'ASC'} by frac, Bits: {'MSB' if best[1] else 'LSB'}-first")
    print(f"[i] HASH (ASCII): {candidate_hex}")

    key = bytes.fromhex(candidate_hex[:32])  # AES-128

    # IV — первые 16 байт payload первого ответа, где rest>=16
    iv = None
    for sec, ms, us, is_resp, i2, rest in all_dnp3:
        if is_resp and len(rest) >= 16:
            iv = rest[:16]
            break
    if not iv:
        raise SystemExit("[-] IV не найден.")
    print(f"[i] IV: {iv.hex()}")

    # ciphertext — ищем самый большой ответ
    ct = None
    maxlen = 0
    for sec, ms, us, is_resp, i2, rest in all_dnp3:
        if is_resp and len(rest) > maxlen:
            maxlen = len(rest)
            ct = rest
    if ct is None or len(ct) <= 16:
        raise SystemExit("[-] Не нашли ciphertext.")
    if ct.startswith(iv):
        ct = ct[16:]

    pt = unpad(AES.new(key, AES.MODE_CBC, iv=iv).decrypt(ct), 16)
    flag = pt.decode('utf-8', errors='replace')
    print("[+] FLAG:", flag)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python3 solve.py dump.pcapng")
        sys.exit(1)
    main(sys.argv[1])
